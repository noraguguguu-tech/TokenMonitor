import threading
from datetime import datetime
from time import perf_counter

import customtkinter as ctk

from api_client import get_usage
from config import (
    DAILY_BUDGET_USD,
    DEFAULT_BACKUP_PROVIDER,
    DEFAULT_PROVIDER,
    PROVIDERS,
)
from database import (
    calculate_cost,
    export_records_to_csv,
    get_records,
    get_stats,
    get_today_stats,
    save_benchmark_result,
    save_record,
)


WINDOW_BG = "#F7F7F5"
CARD_BG = "#FFFFFF"
SURFACE_BG = "#F0F0EE"
PRIMARY_TEXT = "#1A1A18"
SECONDARY_TEXT = "#6B6B66"
MUTED_TEXT = "#A3A39C"
BORDER = "#E5E5E2"
ACCENT = "#3B5EDB"
ACCENT_SOFT = "#E8ECFB"

REFRESH_MS = 60_000
request_in_progress = False
health_check_in_progress = False
benchmark_in_progress = False
auto_refresh_job = None
last_success_provider = None


def primary_provider():
    return primary_var.get()


def backup_provider():
    return backup_var.get()


def set_status(text, color):
    colors = {
        "green": "#2E7D32",
        "orange": "#B26A00",
        "red": "#C62828",
        "gray": SECONDARY_TEXT,
    }
    status_label.configure(text=text, text_color=colors.get(color, color))


def short_error(error_message):
    lowered = error_message.lower()
    if "401" in error_message or "api key" in lowered:
        return "Key错误"
    if "402" in error_message or "insufficient" in lowered:
        return "无额度"
    if "429" in error_message or "rate limit" in lowered:
        return "限速"
    return "失败"


def attempt_order():
    primary = primary_provider()
    backup = backup_provider()
    return [primary] if primary == backup else [primary, backup]


def refresh_stats(provider_name=None):
    total, count, _cost = get_stats(provider_name)
    today_total, today_count, today_cost = get_today_stats(provider_name)
    percent = min(today_cost / DAILY_BUDGET_USD, 1) if DAILY_BUDGET_USD > 0 else 0

    if not request_in_progress:
        token_label.configure(text=f"{total:,}")

    subtitle_label.configure(
        text=f"累计 tokens · 今日 {today_total:,} · {today_count:,} 次请求"
    )
    budget_value_label.configure(
        text=f"${today_cost:.4f} / ${DAILY_BUDGET_USD:.2f}"
    )
    budget_bar.set(percent)
    trend_title.configure(text=f"7日趋势 · 累计 {total:,} tokens")


def refresh_history(provider_name=None):
    records = get_records(provider_name, limit=3)

    for label in history_rows:
        label.configure(text="")

    if not records:
        history_rows[0].configure(text="暂无记录")
        return

    for index, record in enumerate(records):
        time_text = record["timestamp"][11:16]
        history_rows[index].configure(
            text=(
                f"{time_text:<7}"
                f"{record['provider']:<14}"
                f"{record['total_tokens']:>5}"
                f"    ${record['cost']:.6f}"
            )
        )


def refresh_trend(provider_name=None):
    records = list(reversed(get_records(provider_name, limit=20)))
    values = [record["total_tokens"] for record in records]

    trend_canvas.delete("all")

    width = 440
    height = 82
    padding_x = 16
    padding_y = 12

    if len(values) < 2:
        trend_canvas.create_text(
            width / 2,
            height / 2,
            text="暂无趋势",
            fill=MUTED_TEXT,
            font=("Segoe UI", 12)
        )
        return

    low = min(values)
    high = max(values)
    span = max(high - low, 1)
    step = (width - padding_x * 2) / (len(values) - 1)
    points = []

    for index, value in enumerate(values):
        x = padding_x + index * step
        y = height - padding_y - ((value - low) / span) * (height - padding_y * 2)
        points.extend([x, y])

    trend_canvas.create_line(points, fill=ACCENT, width=2, smooth=True)
    trend_canvas.create_oval(
        points[-2] - 3,
        points[-1] - 3,
        points[-2] + 3,
        points[-1] + 3,
        fill=ACCENT,
        outline=ACCENT
    )


def refresh_dashboard(provider_name=None):
    refresh_stats(provider_name)
    refresh_trend(provider_name)
    refresh_history(provider_name)


def budget_exceeded():
    _tokens, _count, today_cost = get_today_stats()
    return DAILY_BUDGET_USD > 0 and today_cost >= DAILY_BUDGET_USD


def update_success(usage, fallback_note=None):
    global last_success_provider

    provider_name = usage["provider"]
    input_tokens = int(usage["input_tokens"])
    output_tokens = int(usage["output_tokens"])
    total_tokens = int(usage["total_tokens"])
    cost = calculate_cost(provider_name, input_tokens, output_tokens, total_tokens)
    last_success_provider = provider_name

    detail_label.configure(
        text=f"本次 {total_tokens:,} tokens · 输入 {input_tokens:,} · 输出 {output_tokens:,} · ${cost:.6f}"
    )
    model_label.configure(text=f"{provider_name} · {usage['model']}")

    if fallback_note:
        set_status(fallback_note, "orange")
    else:
        set_status("就绪", "gray")

    refresh_dashboard(provider_name)


def finish_request(usage=None, error=None, fallback_note=None):
    global request_in_progress

    request_in_progress = False
    refresh_button.configure(state="normal")

    if error:
        token_label.configure(text="N/A")
        detail_label.configure(text="未保存记录")
        model_label.configure(text=f"主 {primary_provider()} · 备 {backup_provider()}")
        set_status(error, "red")
        refresh_dashboard(last_success_provider or primary_provider())
        return

    save_record(usage)
    update_success(usage, fallback_note)


def try_providers():
    errors = []

    for index, provider_name in enumerate(attempt_order()):
        try:
            usage = get_usage(provider_name)
            if index == 0:
                return usage, None, None

            failed_provider, failed_error = errors[-1]
            note = f"{failed_provider} {short_error(failed_error)}，已用 {provider_name}"
            return usage, None, note
        except Exception as exc:
            errors.append((provider_name, str(exc)))

    error_text = "；".join(
        f"{provider} {short_error(error)}"
        for provider, error in errors
    )
    return None, error_text or "主备均不可用", None


def refresh_now():
    global request_in_progress

    if request_in_progress:
        return

    if budget_exceeded():
        set_status("今日预算已用完", "orange")
        auto_var.set(False)
        toggle_auto_refresh()
        return

    request_in_progress = True
    refresh_button.configure(state="disabled")
    set_status("连接中", "gray")

    def worker():
        usage, error, fallback_note = try_providers()
        app.after(
            0,
            lambda: finish_request(
                usage=usage,
                error=error,
                fallback_note=fallback_note
            )
        )

    threading.Thread(target=worker, daemon=True).start()


def finish_health_check(results):
    global health_check_in_progress

    health_check_in_progress = False
    health_button.configure(state="normal")
    rows = []

    for provider_name, error in results:
        rows.append(
            f"{provider_name}: {short_error(error)}" if error else f"{provider_name}: 可用"
        )

    set_status(" · ".join(rows), "gray")


def check_all_providers():
    global health_check_in_progress

    if health_check_in_progress:
        return

    health_check_in_progress = True
    health_button.configure(state="disabled")
    set_status("正在检测", "gray")

    def worker():
        results = []
        for provider_name in provider_names:
            try:
                get_usage(provider_name)
                results.append((provider_name, None))
            except Exception as exc:
                results.append((provider_name, str(exc)))

        app.after(0, lambda: finish_health_check(results))

    threading.Thread(target=worker, daemon=True).start()


def finish_benchmark(results):
    global benchmark_in_progress

    benchmark_in_progress = False
    benchmark_button.configure(state="normal")
    rows = []

    for result in results:
        if result["status"] == "ok":
            rows.append(f"{result['provider']}: {result['latency_ms']}ms")
        else:
            rows.append(f"{result['provider']}: {result['message']}")

    set_status("测速 " + " · ".join(rows), "gray")


def benchmark_providers():
    global benchmark_in_progress

    if benchmark_in_progress:
        return

    if budget_exceeded():
        set_status("预算已满，跳过测速", "orange")
        return

    benchmark_in_progress = True
    benchmark_button.configure(state="disabled")
    set_status("正在测速", "gray")

    def worker():
        results = []

        for provider_name in provider_names:
            started_at = perf_counter()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            try:
                usage = get_usage(provider_name)
                latency_ms = int((perf_counter() - started_at) * 1000)
                input_tokens = int(usage["input_tokens"])
                output_tokens = int(usage["output_tokens"])
                total_tokens = int(usage["total_tokens"])
                cost = calculate_cost(
                    provider_name,
                    input_tokens,
                    output_tokens,
                    total_tokens
                )
                result = {
                    "timestamp": timestamp,
                    "provider": provider_name,
                    "status": "ok",
                    "latency_ms": latency_ms,
                    "total_tokens": total_tokens,
                    "cost": cost,
                    "message": "ok",
                }
            except Exception as exc:
                latency_ms = int((perf_counter() - started_at) * 1000)
                result = {
                    "timestamp": timestamp,
                    "provider": provider_name,
                    "status": "error",
                    "latency_ms": latency_ms,
                    "total_tokens": 0,
                    "cost": 0.0,
                    "message": short_error(str(exc)),
                }

            save_benchmark_result(result)
            results.append(result)

        app.after(0, lambda: finish_benchmark(results))

    threading.Thread(target=worker, daemon=True).start()


def export_csv():
    path, count = export_records_to_csv()
    set_status(f"已导出 {count} 条到 {path}", "green")


def schedule_auto_refresh():
    global auto_refresh_job

    if not auto_var.get():
        auto_refresh_job = None
        return

    refresh_now()
    auto_refresh_job = app.after(REFRESH_MS, schedule_auto_refresh)


def toggle_auto_refresh():
    global auto_refresh_job

    if auto_refresh_job:
        app.after_cancel(auto_refresh_job)
        auto_refresh_job = None

    if auto_var.get():
        schedule_auto_refresh()
    else:
        set_status("自动刷新关闭", "gray")


def provider_changed(_value):
    global last_success_provider

    last_success_provider = None
    total, _count, _cost = get_stats(primary_provider())
    token_label.configure(text=f"{total:,}")
    detail_label.configure(text="手动刷新")
    model_label.configure(text=f"主 {primary_provider()} · 备 {backup_provider()}")
    set_status("主备已更新", "gray")
    refresh_dashboard(primary_provider())


def swap_providers():
    primary = primary_provider()
    backup = backup_provider()
    primary_var.set(backup)
    backup_var.set(primary)
    provider_changed(None)
    set_status("主备已交换", "gray")


def close_app():
    app.destroy()


def start_move(event):
    global drag_x, drag_y
    drag_x = event.x
    drag_y = event.y


def move_window(event):
    x = app.winfo_x() + event.x - drag_x
    y = app.winfo_y() + event.y - drag_y
    app.geometry(f"+{x}+{y}")


def make_menu(parent, variable, width=140):
    return ctk.CTkOptionMenu(
        parent,
        values=provider_names,
        variable=variable,
        command=provider_changed,
        width=width,
        height=38,
        corner_radius=10,
        fg_color=SURFACE_BG,
        button_color=SURFACE_BG,
        button_hover_color=BORDER,
        text_color=PRIMARY_TEXT,
        dropdown_fg_color=CARD_BG,
        dropdown_hover_color=SURFACE_BG,
        dropdown_text_color=PRIMARY_TEXT,
    )


def make_action_button(parent, text, command, width, primary=False):
    return ctk.CTkButton(
        parent,
        text=text,
        height=52,
        width=width,
        corner_radius=10,
        fg_color=ACCENT if primary else CARD_BG,
        hover_color="#2F4FC1" if primary else SURFACE_BG,
        text_color=CARD_BG if primary else PRIMARY_TEXT,
        border_width=0 if primary else 1,
        border_color=BORDER,
        font=("Segoe UI", 15, "bold"),
        command=command,
    )


def make_provider_selector(parent, badge_text, variable, badge_bg, badge_fg):
    frame = ctk.CTkFrame(
        parent,
        fg_color=SURFACE_BG,
        corner_radius=12,
        border_width=1,
        border_color=BORDER,
    )

    badge = ctk.CTkLabel(
        frame,
        text=badge_text,
        font=("Segoe UI", 11, "bold"),
        text_color=badge_fg,
        fg_color=badge_bg,
        corner_radius=8,
        width=44,
        height=24,
    )
    badge.pack(side="left", padx=(12, 6), pady=9)

    menu = make_menu(frame, variable, width=150)
    menu.pack(side="left", padx=(0, 8), pady=6)

    return frame


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk(fg_color=WINDOW_BG)
app.title("Token monitor")
app.geometry("630x850")
app.overrideredirect(True)
app.attributes("-alpha", 0.98)
app.attributes("-topmost", True)

drag_x = 0
drag_y = 0

provider_names = list(PROVIDERS.keys())
initial_primary = DEFAULT_PROVIDER if DEFAULT_PROVIDER in PROVIDERS else provider_names[0]
initial_backup = (
    DEFAULT_BACKUP_PROVIDER
    if DEFAULT_BACKUP_PROVIDER in PROVIDERS
    else provider_names[-1]
)

primary_var = ctk.StringVar(value=initial_primary)
backup_var = ctk.StringVar(value=initial_backup)
auto_var = ctk.BooleanVar(value=False)

card = ctk.CTkFrame(
    app,
    corner_radius=22,
    fg_color=CARD_BG,
    border_width=1,
    border_color=BORDER,
)
card.pack(padx=28, pady=28, fill="both", expand=True)
card.grid_columnconfigure(0, weight=1)
card.grid_columnconfigure(1, weight=0)
card.grid_columnconfigure(2, weight=1)

title = ctk.CTkLabel(
    card,
    text="Token monitor",
    font=("Segoe UI", 22, "bold"),
    text_color=PRIMARY_TEXT,
)
title.grid(row=0, column=0, columnspan=2, padx=36, pady=(34, 22), sticky="w")

close_button = ctk.CTkButton(
    card,
    text="×",
    width=32,
    height=32,
    corner_radius=16,
    fg_color=CARD_BG,
    hover_color=SURFACE_BG,
    text_color=SECONDARY_TEXT,
    font=("Segoe UI", 24),
    command=close_app,
)
close_button.grid(row=0, column=2, padx=30, pady=(28, 18), sticky="e")

provider_frame = ctk.CTkFrame(card, fg_color="transparent")
provider_frame.grid(row=1, column=0, columnspan=3, padx=36, pady=(0, 18), sticky="ew")
provider_frame.grid_columnconfigure(0, weight=1)
provider_frame.grid_columnconfigure(1, weight=0)
provider_frame.grid_columnconfigure(2, weight=1)

primary_selector = make_provider_selector(
    provider_frame,
    "主用",
    primary_var,
    ACCENT_SOFT,
    ACCENT,
)
primary_selector.grid(row=0, column=0, sticky="ew")

swap_button = ctk.CTkButton(
    provider_frame,
    text="⇄",
    width=36,
    height=36,
    corner_radius=18,
    fg_color=CARD_BG,
    hover_color=SURFACE_BG,
    text_color=SECONDARY_TEXT,
    font=("Segoe UI", 18, "bold"),
    command=swap_providers,
)
swap_button.grid(row=0, column=1, padx=10)

backup_selector = make_provider_selector(
    provider_frame,
    "备用",
    backup_var,
    SURFACE_BG,
    SECONDARY_TEXT,
)
backup_selector.grid(row=0, column=2, sticky="ew")

action_frame = ctk.CTkFrame(card, fg_color="transparent")
action_frame.grid(row=2, column=0, columnspan=3, padx=36, pady=(0, 34), sticky="ew")
for index in range(4):
    action_frame.grid_columnconfigure(index, weight=1)

refresh_button = make_action_button(action_frame, "刷新", refresh_now, 0, primary=True)
refresh_button.grid(row=0, column=0, padx=(0, 10), sticky="ew")

health_button = make_action_button(action_frame, "检测", check_all_providers, 0)
health_button.grid(row=0, column=1, padx=(0, 10), sticky="ew")

benchmark_button = make_action_button(action_frame, "测速", benchmark_providers, 0)
benchmark_button.grid(row=0, column=2, padx=(0, 10), sticky="ew")

export_button = make_action_button(action_frame, "导出", export_csv, 0)
export_button.grid(row=0, column=3, sticky="ew")

divider_top = ctk.CTkFrame(card, height=1, fg_color=BORDER)
divider_top.grid(row=3, column=0, columnspan=3, padx=36, pady=(0, 34), sticky="ew")

token_label = ctk.CTkLabel(
    card,
    text="0",
    font=("Segoe UI", 48, "bold"),
    text_color=PRIMARY_TEXT,
)
token_label.grid(row=4, column=0, columnspan=3, sticky="n")

status_label = ctk.CTkLabel(
    card,
    text="就绪",
    font=("Segoe UI", 15, "bold"),
    text_color=SECONDARY_TEXT,
)
status_label.grid(row=5, column=0, columnspan=3, pady=(2, 0), sticky="n")

subtitle_label = ctk.CTkLabel(
    card,
    text="累计 tokens · 今日 0 · 0 次请求",
    font=("Segoe UI", 15, "bold"),
    text_color=MUTED_TEXT,
)
subtitle_label.grid(row=6, column=0, columnspan=3, pady=(0, 26), sticky="n")

divider_mid = ctk.CTkFrame(card, height=1, fg_color=BORDER)
divider_mid.grid(row=7, column=0, columnspan=3, padx=36, pady=(0, 28), sticky="ew")

budget_label = ctk.CTkLabel(
    card,
    text="今日预算",
    font=("Segoe UI", 16, "bold"),
    text_color=SECONDARY_TEXT,
)
budget_label.grid(row=8, column=0, padx=36, sticky="w")

budget_value_label = ctk.CTkLabel(
    card,
    text=f"$0.0000 / ${DAILY_BUDGET_USD:.2f}",
    font=("Segoe UI", 16, "bold"),
    text_color=PRIMARY_TEXT,
)
budget_value_label.grid(row=8, column=2, padx=36, sticky="e")

budget_bar = ctk.CTkProgressBar(
    card,
    height=6,
    corner_radius=3,
    progress_color=ACCENT,
    fg_color=SURFACE_BG,
)
budget_bar.grid(row=9, column=0, columnspan=3, padx=36, pady=(10, 32), sticky="ew")

trend_title = ctk.CTkLabel(
    card,
    text="7日趋势 · 累计 0 tokens",
    font=("Segoe UI", 17, "bold"),
    text_color=SECONDARY_TEXT,
)
trend_title.grid(row=10, column=0, columnspan=3, padx=36, sticky="w")

trend_canvas = ctk.CTkCanvas(
    card,
    width=440,
    height=82,
    bg=CARD_BG,
    highlightthickness=0,
)
trend_canvas.grid(row=11, column=0, columnspan=3, padx=36, pady=(8, 34), sticky="ew")

history_title = ctk.CTkLabel(
    card,
    text="最近请求",
    font=("Segoe UI", 17, "bold"),
    text_color=SECONDARY_TEXT,
)
history_title.grid(row=12, column=0, columnspan=3, padx=36, pady=(0, 8), sticky="w")

history_rows = []
for row_index in range(3):
    row_label = ctk.CTkLabel(
        card,
        text="",
        font=("Consolas", 14),
        text_color=SECONDARY_TEXT,
        anchor="w",
    )
    row_label.grid(
        row=13 + row_index,
        column=0,
        columnspan=3,
        padx=36,
        pady=(0, 7),
        sticky="ew"
    )
    history_rows.append(row_label)

detail_label = ctk.CTkLabel(
    card,
    text="手动刷新",
    font=("Segoe UI", 12),
    text_color=MUTED_TEXT,
)
detail_label.grid(row=16, column=0, columnspan=3, padx=36, pady=(4, 0), sticky="w")

model_label = ctk.CTkLabel(
    card,
    text=f"主 {initial_primary} · 备 {initial_backup}",
    font=("Segoe UI", 12),
    text_color=MUTED_TEXT,
)
model_label.grid(row=17, column=0, columnspan=3, padx=36, pady=(0, 14), sticky="w")

auto_switch = ctk.CTkSwitch(
    card,
    text="每60秒自动刷新",
    variable=auto_var,
    command=toggle_auto_refresh,
    font=("Segoe UI", 13),
    text_color=SECONDARY_TEXT,
    progress_color=ACCENT,
    button_color=CARD_BG,
    button_hover_color=SURFACE_BG,
)
auto_switch.grid(row=17, column=2, padx=36, pady=(0, 14), sticky="e")

app.bind_all("<Button-1>", start_move)
app.bind_all("<B1-Motion>", move_window)

refresh_dashboard(initial_primary)

app.mainloop()
