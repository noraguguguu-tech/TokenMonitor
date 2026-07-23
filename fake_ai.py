from flask import Flask, jsonify
import random


app = Flask(__name__)


@app.route("/chat")
def chat():

    token = random.randint(500, 3000)

    return jsonify(
        {
            "input_tokens": token,
            "output_tokens": token // 2,
            "total_tokens": token + token // 2
        }
    )


if __name__ == "__main__":

    app.run(
        port=5000
    )