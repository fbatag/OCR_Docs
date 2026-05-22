#from google import genai
from google.genai import types

general_instructions="Extraia os dados do documento para o formato json esppecificado, segundo as instruções:"

safety_settings = [types.SafetySetting(
              category="HARM_CATEGORY_HATE_SPEECH",
              threshold="OFF"
            ),types.SafetySetting(
              category="HARM_CATEGORY_DANGEROUS_CONTENT",
              threshold="OFF"
            ),types.SafetySetting(
              category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
              threshold="OFF"
            ),types.SafetySetting(
              category="HARM_CATEGORY_HARASSMENT",
              threshold="OFF"
        )]

def getGenAiConfig(response_schema):
    if response_schema:
      return types.GenerateContentConfig(
          #temperature = 0.5,
          safety_settings=safety_settings,
          #system_instruction=[types.Part.from_text(text=general_instructions)],
          response_mime_type="application/json",
          response_schema=response_schema
      )
    else:
      return types.GenerateContentConfig(
          #temperature = 0.5,
          safety_settings=safety_settings,
          #system_instruction=[types.Part.from_text(text=general_instructions)],
      )
       

