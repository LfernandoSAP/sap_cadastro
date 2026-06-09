# Protótipo - Cadastro de Substâncias Químicas no SAP

## Linguagem escolhida

Python foi escolhido pela simplicidade para prototipação, clareza da lógica e boa integração com planilhas via `pandas` e `openpyxl`.

## Como executar

```bash
pip install -r requirements.txt
python main.py
```

Para abrir a interface web local:

```bash
streamlit run app.py
```

A aplicação ficará disponível em:

```text
http://localhost:8501
```

O projeto tenta carregar automaticamente os arquivos:

- `Dados Geral.xlsx`
- `Dados de Centro.xlsx`

Também aceita os anexos extraídos do DOCX usados neste workspace:

- `extracted_attachments/Microsoft_Excel_Worksheet.xlsx`
- `extracted_attachments/Microsoft_Excel_Worksheet1.xlsx`

Se os Excel não forem encontrados, a demonstração roda com dados simulados embutidos no `main.py`.

## Estrutura

```text
app.py                  # interface web local com Streamlit
src/
  carregar_dados.py      # leitura e merge dos dois Excel
  normalizar.py          # normalização de campos-chave
  consulta.py            # consultas por atributo
  decisao.py             # função avaliar_cadastro
  inconsistencias.py     # detecção de divergências NCM e Controlado
main.py                  # demonstração via terminal
requirements.txt
```

## Lógica de cruzamento

Os dois arquivos são lidos com `pandas`, as colunas são mapeadas de forma tolerante a variações de caixa e espaços, e o cruzamento é feito por `Código Material`.

Após o merge, a base esperada contém:

`Código Material`, `Descrição`, `Tipo de Material`, `Unidade de Medida`, `Centro`, `CAS`, `DCB`, `NCM`, `Controlado`.

## Regra de decisão

A função principal é:

```python
avaliar_cadastro(cas, dcb, unidade_medida, tipo_material, centro)
```

Ela busca materiais com mesmo CAS ou DCB. A descrição é usada apenas como apoio à consulta, nunca como critério principal de decisão.

A prioridade aplicada é:

1. Mesma UM, mesmo tipo e mesmo centro: duplicidade, não cadastrar.
2. Mesma UM e mesmo tipo, mas outro centro: avaliar extensão/cópia.
3. UM diferente e mesmo tipo: cadastrar cópia com nova UM.
4. Mesma UM e tipo diferente: cadastrar cópia com novo tipo.
5. UM diferente e tipo diferente: cadastrar cópia revisando UM e tipo.
6. CAS/DCB não encontrados: criar novo cadastro.
7. CAS e DCB ausentes: solicitar complemento técnico.

DCB ausente não bloqueia a análise quando CAS existe. O campo `Controlado` vazio é normalizado como `Não controlado`.

## Inconsistências

O módulo `inconsistencias.py` agrupa registros por CAS e por DCB e gera alertas para:

- mesmo CAS/DCB com NCM diferente;
- mesmo CAS/DCB com classificação `Controlado` diferente.

Esses alertas não bloqueiam a sugestão de cadastro; eles indicam necessidade de validação fiscal, regulatória ou técnica.

## Como a solução ajuda

A solução reduz duplicidades ao tirar a decisão do texto livre da descrição e priorizar CAS/DCB, unidade, tipo de material e centro. Também reduz retrabalho ao sugerir quando reaproveitar, copiar ou estender materiais existentes. Os alertas de NCM e `Controlado` ajudam a antecipar riscos fiscais e regulatórios antes de um novo cadastro ser criado.
