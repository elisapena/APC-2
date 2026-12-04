import re
from pathlib import Path

html = (Path(__file__).parent / "site" / "variaveis.html").read_text(encoding="utf-8")
achou = re.search(r'var URL_CORRECAO = ("[^"]*");', html)
print("URL dentro do site:", achou.group(1) if achou else "não encontrada")
