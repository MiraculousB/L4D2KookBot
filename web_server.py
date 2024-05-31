from flask import Flask, request, redirect

class WebServer:
    app = Flask(__name__)

    @app.route("/redirect", methods=["GET"])
    def redirect_to_target():
        target_url = request.args.get("target")
        if target_url:
            return redirect(target_url)
        else:
            return "Missing 'target' parameter", 400


    def run(self):
        self.app.run(
            port=443,
            ssl_context=(
                r"./cert/public.crt",
                r"./cert/private.key",
            ),
            host="0.0.0.0"
        )

if __name__ == "__main__":
    WebServer().run()
