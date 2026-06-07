import os
from flask import Flask, request, render_template
import signal
from types import FrameType
import sys
from util import logger, logging_flush, get_iap_user
from docs import read_doc

print("(RE)LOADING APPLICATION")
# se der o erro
# 'DECODER routines', '', 'unsupported'
#  rodando local, setar ou limpar as vars abaixo
#export GOOGLE_API_USE_CLIENT_CERTIFICATE="false"
#export GOOGLE_API_USE_MTLS="never"


app = Flask(__name__)
timezone = None

def get_user_version_info():
    return "User: " + get_iap_user(request) + " -  Version: 1.0.1"

@app.route("/readDoc", methods=["POST"])
def readDocApi():
    print("METHOD: readDocApi")
    return read_doc()

@app.route("/", methods=["GET", "POST"])
def index():
    print("METHOD: index -> " + request.method)
    return renderIndex()

def renderIndex(page="index.html"):
    print("METHOD: renderIndex -> ")
    return render_template(page, user_version_info=get_user_version_info())

def shutdown_handler(signal: int, frame: FrameType) -> None:
    logger.info("Signal received, safely shutting down.")
    logging_flush()
    print("Exiting process.", flush=True)
    sys.exit(0)

if __name__ == "__main__":
    # handles Ctrl-C locally
    signal.signal(signal.SIGINT, shutdown_handler)

    app.run(host="127.0.0.1", port=8080, debug=True)
else:
    # handles Cloud Run container termination
    signal.signal(signal.SIGTERM, shutdown_handler)
# [END cloudrun_sigterm_handler]