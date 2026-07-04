import json
import os
import urllib.error
import urllib.request

from flask import Flask, render_template_string, request


app = Flask(__name__)

PREDICT_URL = os.environ.get("PREDICT_URL", "http://127.0.0.1:80/predict")
FEATURES = [
    ("sepal_length", "Sepal length", 5.1),
    ("sepal_width", "Sepal width", 3.5),
    ("petal_length", "Petal length", 1.4),
    ("petal_width", "Petal width", 0.2),
]
CLASS_NAMES = {
    0: "setosa",
    1: "versicolor",
    2: "virginica",
}

PAGE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Iris Predictor</title>
    <style>
      :root {
        color-scheme: light;
        font-family: Arial, Helvetica, sans-serif;
        color: #18202a;
        background: #f6f7f9;
      }

      body {
        margin: 0;
      }

      main {
        max-width: 760px;
        margin: 0 auto;
        padding: 48px 20px;
      }

      h1 {
        margin: 0 0 8px;
        font-size: 32px;
        line-height: 1.15;
      }

      .hint {
        margin: 0 0 28px;
        color: #526070;
        font-size: 15px;
      }

      form {
        display: grid;
        gap: 18px;
        padding: 24px;
        border: 1px solid #d8dde5;
        border-radius: 8px;
        background: #ffffff;
      }

      .grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 16px;
      }

      label {
        display: grid;
        gap: 7px;
        font-weight: 700;
        font-size: 14px;
      }

      input {
        width: 100%;
        box-sizing: border-box;
        border: 1px solid #bcc5d1;
        border-radius: 6px;
        padding: 11px 12px;
        font-size: 16px;
      }

      button {
        justify-self: start;
        border: 0;
        border-radius: 6px;
        padding: 11px 18px;
        background: #1f6feb;
        color: #ffffff;
        font-size: 16px;
        font-weight: 700;
        cursor: pointer;
      }

      .result,
      .error {
        margin-top: 18px;
        padding: 16px;
        border-radius: 8px;
        background: #ffffff;
        border: 1px solid #d8dde5;
      }

      .result strong {
        display: block;
        margin-top: 4px;
        font-size: 24px;
      }

      .error {
        border-color: #e2a9a9;
        background: #fff7f7;
        color: #8a1f1f;
      }

      @media (max-width: 620px) {
        main {
          padding: 28px 14px;
        }

        .grid {
          grid-template-columns: 1fr;
        }
      }
    </style>
  </head>
  <body>
    <main>
      <h1>Iris Predictor</h1>
      <p class="hint">Enter flower measurements in centimeters.</p>

      <form method="post">
        <div class="grid">
          {% for key, label, default in features %}
            <label>
              {{ label }}
              <input
                name="{{ key }}"
                type="number"
                step="0.1"
                min="0"
                required
                value="{{ values.get(key, default) }}"
              >
            </label>
          {% endfor %}
        </div>
        <button type="submit">Predict</button>
      </form>

      {% if prediction is not none %}
        <section class="result" aria-live="polite">
          Prediction
          <strong>{{ prediction }} - {{ class_name }}</strong>
        </section>
      {% endif %}

      {% if error %}
        <section class="error" aria-live="polite">{{ error }}</section>
      {% endif %}
    </main>
  </body>
</html>
"""


def call_predict_endpoint(values):
    payload = json.dumps({"input": values}).encode("utf-8")
    req = urllib.request.Request(
        PREDICT_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


@app.route("/", methods=["GET", "POST"])
def index():
    values = {}
    prediction = None
    class_name = None
    error = None

    if request.method == "POST":
        try:
            values = {
                key: float(request.form[key])
                for key, _, _ in FEATURES
            }
            response = call_predict_endpoint(list(values.values()))
            prediction = int(response["prediction"])
            class_name = CLASS_NAMES.get(prediction, "unknown")
        except (KeyError, ValueError):
            error = "Enter a valid number for every measurement."
        except urllib.error.URLError:
            error = f"Could not reach predict endpoint at {PREDICT_URL}."
        except Exception as exc:
            error = f"Prediction failed: {exc}"

    return render_template_string(
        PAGE,
        features=FEATURES,
        values=values,
        prediction=prediction,
        class_name=class_name,
        error=error,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
