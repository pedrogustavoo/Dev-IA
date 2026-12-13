import json

def carregar_historico(caminho="historico.json"):
    try:
        with open(caminho, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, FileExistsError, json.decoder.JSONDecodeError):
        return []
historico = carregar_historico()

def limitar_historico(limite=20):
    if len(historico) > limite:
        del historico [:-limite]


def guardar_historico(role, content):
    historico.append({"role": role, "content": content})
    limitar_historico()
    salvar_historico()
    
def salvar_historico(caminho="historico.json"):
    with open (caminho, "w", encoding="utf-8") as save:
        json.dump(historico,save,indent=4,ensure_ascii=False)