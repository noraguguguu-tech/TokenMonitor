import customtkinter as ctk
from database import (
    save_record,
    get_stats,
    load_history
)
from api_client import get_token


DATA_FILE = "data/token_history.txt"

PRICE_PER_MILLION_TOKEN = 2.5



# =====================
# AI请求
# =====================

def get_ai_token():

    try:

        token = get_token()


        save_record(token)


        update_ui(token)


    except:

        status_label.configure(
            text="AI服务器未连接"
        )



# =====================
# UI更新
# =====================

def update_ui(token):

    total, count, cost = get_stats()


    token_label.configure(
        text=f"本次 Token\n{token}"
    )


    stats_label.configure(
        text=(
            f"累计 Token: {total}\n"
            f"调用次数: {count}\n"
            f"费用: ${cost:.4f}"
        )
    )


    status_label.configure(
        text="服务器连接正常"
    )



def auto_refresh():

    get_ai_token()

    app.after(
        5000,
        auto_refresh
    )



# =====================
# 主窗口
# =====================

ctk.set_appearance_mode(
    "dark"
)


app = ctk.CTk()


app.title(
    "AI Token Monitor v1.0"
)


app.geometry(
    "400x500"
)


# 始终置顶
app.attributes(
    "-topmost",
    True
)



title = ctk.CTkLabel(
    app,
    text="AI Token Monitor",
    font=("Arial",25)
)

title.pack(
    pady=20
)



token_label = ctk.CTkLabel(
    app,
    text="等待数据",
    font=("Arial",22)
)

token_label.pack(
    pady=20
)



stats_label = ctk.CTkLabel(
    app,
    text="",
    font=("Arial",16)
)

stats_label.pack(
    pady=20
)



status_label = ctk.CTkLabel(
    app,
    text="启动中..."
)

status_label.pack(
    pady=10
)



refresh_button = ctk.CTkButton(
    app,
    text="立即刷新",
    command=get_ai_token
)

refresh_button.pack(
    pady=20
)



auto_refresh()


app.mainloop()