DOC_TYPE={"type":"STRING","enum":["CNH","RG","CN", "CC", "FALSO", "NA"]}

CNH = {
  "type": "object",
  "properties": {
    "cpf": {
      "type": "string",
      "description": "Número do Cadastro de Pessoas Físicas (CPF)."
    },
    "nome": {
      "type": "string",
      "description": "Nome completo do indivíduo."
    },
    "nome_pai": {
      "type": "string",
      "description": "Nome do pai."
    },
    "nome_mae": {
      "type": "string",
      "description": "Nome da mãe."
    },
    "data_nascimento": {
      "type": "string",
      "description": "Data de nascimento."
    },
    "validade": {
      "type": "string",
      "description": "Data de validade do documento ou cadastro."
    },
    "valido": {
      "type": "string",
      "description": "Indica se o cadastro está válido.",
      "enum": [
        "sim",
        "nao",
        "suspeito"
      ]
    }
  }
}

RG = {"type": "object"}
CN = {"type": "object"}
CC = {"type": "object"}
