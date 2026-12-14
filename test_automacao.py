from automacao import para_csv, processar

BOLETO = (
    "BOLETO\nBeneficiário: Exemplo LTDA CNPJ 12.345.678/0001-90\n"
    "Valor: R$ 1.234,56\nVencimento: 10/01/2027"
)


def test_boleto_completo():
    doc = processar(BOLETO)
    assert doc.tipo == "boleto"
    assert doc.valor == 1234.56
    assert doc.vencimento == "10/01/2027"
    assert doc.documento == "12345678000190"


def test_nota_fiscal():
    assert processar("DANFE - Nota Fiscal Eletrônica").tipo == "nota_fiscal"


def test_sem_campos_nao_inventa():
    doc = processar("Ata de reunião da equipe")
    assert doc.tipo == "outro"
    assert doc.valor is None
    assert doc.documento is None


def test_csv():
    csv_texto = para_csv([processar(BOLETO)])
    assert "boleto,1234.56,10/01/2027,12345678000190" in csv_texto
