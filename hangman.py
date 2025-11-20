from flask import Flask, render_template_string, request, jsonify
import random

app = Flask(__name__)

WORDS = ["python", "developer", "hangman", "computer", "programming", "keyboard", "science"]

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Hangman Game</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>
    body {
        font-family: "Poppins", sans-serif;
        background: radial-gradient(circle at top, #7cc6fe, #5d9bff, #4961d3);
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100vh;
        margin: 0;
        color: #fff;
    }

    .container {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        padding: 30px;
        border-radius: 20px;
        width: 380px;
        text-align: center;
        box-shadow: 0 0 20px rgba(255,255,255,0.3);
        animation: fadeIn 1s;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: scale(0.9); }
        to { opacity: 1; transform: scale(1); }
    }

    h1 {
        font-size: 28px;
        margin-bottom: 10px;
        letter-spacing: 1px;
    }

    #word {
        font-size: 32px;
        letter-spacing: 12px;
        margin: 20px 0;
    }

    #message {
        font-size: 18px;
        margin-top: 10px;
        min-height: 25px;
    }

    #wrong {
        color: #ffbdbd;
        margin: 8px;
        min-height: 20px;
    }

    input {
        padding: 10px;
        width: 60px;
        font-size: 22px;
        text-align: center;
        border-radius: 10px;
        border: none;
        outline: none;
        margin-top: 10px;
    }

    .btn {
        margin-top: 15px;
        padding: 12px 25px;
        font-size: 16px;
        border: none;
        border-radius: 10px;
        cursor: pointer;
        transition: 0.3s;
        color: white;
        background: #283c86;
        background: linear-gradient(to right, #283c86, #45a247);
    }

    .btn:hover {
        transform: scale(1.08);
        box-shadow: 0 0 10px rgba(255,255,255,0.4);
    }

    #tries {
        font-size: 20px;
        margin-bottom: 10px;
    }
</style>
</head>

<body>
<div class="container">
    <h1>🎯 Hangman Game</h1>
    <div id="tries"></div>
    <div id="word"></div>
    <div id="message"></div>
    <div id="wrong"></div>

    <input id="guess" maxlength="1" placeholder="A-Z">
    <br>
    <button class="btn" onclick="makeGuess()">Guess</button>
    <button class="btn" onclick="resetGame()">Play Again</button>
</div>

<script>
let word = "";
let guessed = [];
let wrong = [];
let tries = 6;

async function startGame() {
    const res = await fetch('/start');
    const data = await res.json();

    word = data.word.toUpperCase();
    guessed = [];
    wrong = [];
    tries = 6;

    updateUI();
}

function updateUI() {
    // Word letters
    let display = "";
    for (let letter of word) {
        display += guessed.includes(letter) ? letter + " " : "_ ";
    }
    document.getElementById("word").textContent = display;

    // Wrong letters
    document.getElementById("wrong").textContent =
        "❌ Wrong: " + wrong.join(", ");

    // Tries
    document.getElementById("tries").textContent =
        "❤️ Lives Left: " + tries;
}

function disableInput(disabled) {
    document.getElementById("guess").disabled = disabled;
}

function makeGuess() {
    const input = document.getElementById("guess");
    const letter = input.value.toUpperCase();
    input.value = "";

    if (!letter.match(/[A-Z]/)) {
        document.getElementById("message").textContent =
            "⚠️ Enter a valid letter!";
        return;
    }

    fetch("/guess", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ letter })
    })
    .then(res => res.json())
    .then(game => {
        guessed = game.guessed.map(l => l.toUpperCase());
        wrong = game.wrong.map(l => l.toUpperCase());
        tries = game.tries;

        document.getElementById("message").textContent = game.message;

        updateUI();

        if (game.status !== "playing") disableInput(true);
    });
}

function resetGame() {
    disableInput(false);
    startGame();
    document.getElementById("message").textContent = "";
}

startGame();
</script>
</body>
</html>
"""

game = {"word": "", "guessed": [], "wrong": [], "tries": 6}

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/start")
def start():
    game["word"] = random.choice(WORDS)
    game["guessed"] = []
    game["wrong"] = []
    game["tries"] = 6
    return jsonify({"word": game["word"]})

@app.route("/guess", methods=["POST"])
def guess():
    data = request.get_json()
    letter = data["letter"].lower()
    word = game["word"]

    if letter in game["guessed"] or letter in game["wrong"]:
        return jsonify({"message": "Already guessed!", **state("playing")})

    if letter in word:
        game["guessed"].append(letter)
        message = f"Good! '{letter}' is correct."
    else:
        game["wrong"].append(letter)
        game["tries"] -= 1
        message = f"'{letter}' is wrong."

    if all(c in game["guessed"] for c in word):
        return jsonify({"message": "🎉 You Win!", **state("won")})
    elif game["tries"] == 0:
        return jsonify({"message": f"😞 You Lost! Word was '{word}'", **state("lost")})
    else:
        return jsonify({"message": message, **state("playing")})

def state(status):
    return {
        "word": game["word"],
        "guessed": game["guessed"],
        "wrong": game["wrong"],
        "tries": game["tries"],
        "status": status
    }

if __name__ == "__main__":
    app.run(debug=True)
