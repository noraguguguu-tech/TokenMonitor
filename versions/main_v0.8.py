import tkinter as tk
from datetime import datetime
import os
import requests
import matplotlib.pyplot as plt


DATA_FILE = "token_history.txt"

# 示例价格
PRICE_PER_MILLION_TOKEN = 2.5


# =====================
# 数据保存
# =====================

def load_history():

    if os.path.exists(DATA_FILE):

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return file.readlines()

    return []



def save_record(token):

    now = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(DATA_FILE, "a", encoding="utf-8") as file:

        file.write(
            f"{now},{token}\n"
        )



def calculate_stats():

    history = load_history()

    total = 0
    count = 0


    for item in history:

        parts = item.strip().split(",")

        if len(parts) == 2:

            total += int(parts[1])
            count += 1


    cost = (
        total / 1000000
    ) * PRICE_PER_MILLION_TOKEN


    return total, count, cost



# =====================
# 图表
# =====================

def show_chart():

    history = load_history()

    values = []


    for item in history:

        parts = item.strip().split(",")

        if len(parts) == 2:

            values.append(
                int(parts[1])
            )


    if not values:
        return


    plt.figure(figsize=(7,3))

    plt.plot(
        values,
        marker="o"
    )

    plt.title(
        "Token Usage History"
    )

    plt.xlabel(
        "Request"
    )

    plt.ylabel(
        "Token"
    )

    plt.grid(True)

    plt.show()



# =====================
# 请求模拟AI
# =====================

def get_ai_token():

    try:

        response = requests.get(
            "http://127.0.0.1:5000/chat"
        )


        data = response.json()


        token = data["total_tokens"]


        token_label.config(
            text=f"本次 AI Token: {token}"
        )


        save_record(token)


        refresh_history()


        update_stats()



    except Exception as e:


        token_label.config(
            text="AI连接失败"
        )


        print(e)



def auto_refresh():

    get_ai_token()

    window.after(
        5000,
        auto_refresh
    )

# =====================
# 界面
# =====================

window = tk.Tk()

window.title(
    "AI Token Monitor v0.8"
)

window.geometry(
    "450x550"
)



title = tk.Label(
    window,
    text="AI Token Monitor",
    font=("Arial",20)
)

title.pack(
    pady=10
)



# 当前Token

token_label = tk.Label(
    window,
    text="本次 AI Token: 0",
    font=("Arial",14)
)

token_label.pack(
    pady=5
)



# 统计

stats_label = tk.Label(
    window,
    text="",
    font=("Arial",14)
)

stats_label.pack(
    pady=10
)



def update_stats():

    total, count, cost = calculate_stats()


    stats_label.config(

        text=(
            f"累计 Token: {total}\n"
            f"调用次数: {count}\n"
            f"预计费用: ${cost:.4f}"
        )

    )


update_stats()



# 历史

history_title = tk.Label(
    window,
    text="历史记录"
)

history_title.pack()



history_box = tk.Listbox(
    window,
    width=45,
    height=12
)

history_box.pack(
    pady=10
)



def refresh_history():

    history_box.delete(
        0,
        tk.END
    )


    for item in load_history():

        history_box.insert(
            tk.END,
            item.strip()
        )



refresh_history()



# 按钮

ai_button = tk.Button(
    window,
    text="获取AI Token",
    command=get_ai_token
)

ai_button.pack(
    pady=5
)


chart_button = tk.Button(
    window,
    text="查看趋势图",
    command=show_chart
)

chart_button.pack(
    pady=5
)

auto_refresh()

window.mainloop()