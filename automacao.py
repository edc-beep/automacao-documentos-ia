"""Automação de documentos: extração estruturada + classificação.

Recebe o texto de um documento (boleto, nota, contrato, e-mail) e devolve
campos estruturados prontos para planilha/sistema. A extração é
determinística e auditável; um LLM pode entrar depois para documentos
livres, sempre com validação dos campos críticos (valor, data, documento).
"""

from __future__ import annotations

import csv
import io
import re
import unicodedata
from dataclasses import asdict, dataclass


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


TIPOS: list[tuple[str, list[str]]] = [
    ("boleto", ["boleto", "vencimento", "linha digitavel", "codigo de barras"]),
    ("nota_fiscal", ["nota fiscal", "nfe", "danfe", "cfop"]),
    ("contrato", ["contrato", "clausula", "contratante", "contratada"]),
    ("recibo", ["recibo", "recebi de", "referente a"]),
]


@dataclass
class Documento:
    tipo: str
    valor: float | None
    vencimento: str | None
    documento: str | None  # CPF/CNPJ encontrado, só dígitos


def classificar(texto: str) -> str:
    norm = normalizar(texto)
    for tipo, termos in TIPOS:
        if any(t in norm for t in termos):
            return tipo
    return "outro"


def extrair_valor(texto: str) -> float | None:
    m = re.search(r"R\$\s*([\d.]+,\d{2})", texto)
    if not m:
        return None
    return float(m.group(1).replace(".", "").replace(",", "."))


def extrair_vencimento(texto: str) -> str | None:
    m = re.search(r"venc\w*[:\s]*(\d{2}/\d{2}/\d{4})", normalizar(texto))
    if m:
        return m.group(1)
    m = re.search(r"\b(\d{2}/\d{2}/\d{4})\b", texto)
    return m.group(1) if m else None


def extrair_documento(texto: str) -> str | None:
    m = re.search(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b", texto)  # CNPJ
    if not m:
        m = re.search(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", texto)  # CPF
    return re.sub(r"\D", "", m.group(0)) if m else None


def processar(texto: str) -> Documento:
    return Documento(
        tipo=classificar(texto),
        valor=extrair_valor(texto),
        vencimento=extrair_vencimento(texto),
        documento=extrair_documento(texto),
    )


def para_csv(documentos: list[Documento]) -> str:
    saida = io.StringIO()
    escritor = csv.DictWriter(
        saida, fieldnames=["tipo", "valor", "vencimento", "documento"])
    escritor.writeheader()
    for doc in documentos:
        escritor.writerow(asdict(doc))
    return saida.getvalue()


if __name__ == "__main__":
    exemplo = (
        "BOLETO DE COBRANÇA\nBeneficiário: Exemplo LTDA "
        "CNPJ 12.345.678/0001-90\nValor: R$ 1.234,56\n"
        "Vencimento: 10/01/2027"
    )
    print(para_csv([processar(exemplo)]))
