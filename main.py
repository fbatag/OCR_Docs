# Copyright 2021 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

#from IPython.display import Markdown
from google import genai
from google.genai import types
from datetime import datetime
import traceback

import os
import tempfile
import filetype
import json

import signal
import sys
from types import FrameType

from flask import Flask, request, Response
from flask_cors import CORS
from werkzeug.utils import secure_filename
from flask_swagger_ui import get_swaggerui_blueprint
from yaml import Loader, load

import genai_util
from util import logger, logging_flush
import model_prompts
import response_schemas


app = Flask(__name__, static_folder="static", static_url_path="")
CORS_ORIGINS = os.environ.get("CORS_ORIGINS","*")
if CORS_ORIGINS:
    CORS(app, resources={r"*": {"origins": CORS_ORIGINS }})
print(f"Service parameters: CORS_ORIGINS: {CORS_ORIGINS}")

client = genai.Client(vertexai=True, location="global") #project=os.getenv("PROJECT_ID") -> pega do ambiente

CNH = "CNH"
RG = "RG"
CN = "CN"
CC = "CC"

prompt_instructions = {
    CNH: model_prompts.CNH,
    RG: model_prompts.RG,
    CN: model_prompts.CN,
    CC: model_prompts.CC
}

schemas = {
    CNH: response_schemas.CNH,
    RG: response_schemas.RG,
    CN: response_schemas.CN,
    CC: response_schemas.CC
}

### swagger specific ###
SWAGGER_URL = '/docs'
swagger_yml = load(open('./static/openapi.yaml', 'r'), Loader=Loader)
swaggerui_blueprint = get_swaggerui_blueprint(SWAGGER_URL,'/static/openapi.yaml',
    config={
        'spec': swagger_yml
    }
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

       
@app.route("/", methods=["POST"])
def read_doc() -> Response:
    try:
        file_name, mime_type, file_bytes = getDocument()
        model_name = request.form.get("model", "")
        docType = request.form.get("doc-type", "").upper()
        docPart = types.Part(inline_data={"mime_type": mime_type,"data": file_bytes})
        if docType:
            logger.info(f"{file_name} - Rec. DocType: {docType}, Model: {model_name}")
        else:
            docType = classifyDoc(model_name, docPart)
            logger.info(f"{file_name} - Classified DocType: {docType}, Model: {model_name}")
        if not docType in prompt_instructions:
            return errorContent(f"Documento não reconhecido, não suportado ou falso: {docType}")
        return readDoc(model_name, docPart, docType)
    except Exception as e:
        logger.exception(f"{file_name} - Error: {e}")
        traceback.print_exc()
        return errorContent(f"Não foi possível ler o documento. Erro: {e}")

def test(model_name):
    contents = getContents(None, "Que dia é hoje")
    response = client.models.generate_content(
        model = model_name,
        contents = contents,
        config = genai_util.getGenAiConfig(None)
    )
    print("TESTE --- " + response.text)

def classifyDoc(model_name, docPart):
    contents = getContents(docPart, model_prompts.DOC_TYPE)
    response = client.models.generate_content(
        model = model_name,
        contents = contents,
        config = genai_util.getGenAiConfig(response_schemas.DOC_TYPE)
    )
    return json.loads(response.text)

def readDoc(model_name, docPart, docType):
    '''print("PROMPT")
    print(prompt_instructions[docType])
    print("SCHEMA")
    print(schemas[docType])'''
    contents = getContents(docPart, prompt_instructions[docType])
    response = client.models.generate_content(
        model = model_name,
        contents = contents,
        config = genai_util.getGenAiConfig(schemas[docType])
    )
    data = json.loads(response.text)
    data = {"docType": docType, **data}
    return sucessContent(json.dumps(data, indent=4))

def sucessContent(message):    
    return Response(
            status=200,
            mimetype='application/json', 
            response=message
            )   

def errorContent(error):
    return Response(
            status=400,
            response=error
    )

def getContents(docPart, prompt):
    parts = []
    parts.append(types.Part.from_text(text=prompt))
    if docPart:
        parts.append(docPart)
    contents = [
        types.Content(
        role="user",
        parts=parts
        )
    ]
    return contents

def getDocument():
    if not request.files:
        raise Exception("Falta o documento")
    file_storage = next(iter(request.files.values()))
    rec_file_name = file_storage.filename
    file_name = uniquefy_filename(rec_file_name)
    logger.info(f"{file_name} - Received filename: {rec_file_name}")
    file_path = os.path.join(tempfile.gettempdir(), file_name)  
    file_storage.save(file_path)
    mime_type = getMimeType(file_path)
    with open(file_path, "rb") as uploadfile:
        file_bytes = uploadfile.read()
    os.remove(file_path)
    return file_name, mime_type, file_bytes

def uniquefy_filename(filename):
    file_name_ext = secure_filename(filename).split('.')
    string_data = datetime.now().strftime('%Y_%m_%d_%H_%M_%S_%f')
    file_name = file_name_ext[0] + "_" + string_data
    if len(file_name_ext) > 1:
        file_name += "." + file_name_ext[1]
    return file_name

def getMimeType(file_path):
    try:
        content_type = filetype.guess(file_path)
        mime = content_type.mime
        type = mime.split('/')[0]
    except Exception as e:
        raise Exception(f"Não foi possível determinar o tipo do conteúdo: {e}")
    if type != 'image' and mime != 'application/pdf':
        raise Exception(f"O tipo de arquivo {mime} não é suportado")
    return mime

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
