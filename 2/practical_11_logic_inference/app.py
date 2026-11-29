from flask import Flask, render_template, request

import logic

app = Flask(__name__)
N = 11


@app.route("/", methods=["GET", "POST"])
def index():
    values = {f["name"]: f["default"] for f in logic.FIELDS}
    output = None
    if request.method == "POST":
        values = {f["name"]: request.form.get(f["name"], f["default"]) for f in logic.FIELDS}
        try:
            output = logic.run(values)
        except Exception as e:
            output = "Error: " + str(e)
    return render_template("practical.html", n=N, mod=logic, values=values, output=output)


if __name__ == "__main__":
    app.run(debug=True)
