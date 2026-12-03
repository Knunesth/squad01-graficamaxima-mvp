# PDFs

Para apresentar, imprimir e compartilhar. **A fonte são os arquivos Markdown:** edite o `.md` e gere o PDF de novo.

| PDF | Conteúdo |
|---|---|
| [01_Projeto_e_Transparencia.pdf](01_Projeto_e_Transparencia.pdf) | Problema, requisitos, arquitetura, o que funciona e o que não foi verificado |
| [02_Codigo.pdf](02_Codigo.pdf) | O que cada arquivo do código faz |
| [03_Guias.pdf](03_Guias.pdf) | Uso, instalação, variáveis de ambiente, mudança de conta e publicação |
| [04_Testes_e_Relatorios.pdf](04_Testes_e_Relatorios.pdf) | Testes e relatórios datados |
| [05_Prompts_e_Treinamento.pdf](05_Prompts_e_Treinamento.pdf) | Prompts usados com IA, falhas e roteiro de estudo |
| [06_Entrega_Final_Item_1.pdf](06_Entrega_Final_Item_1.pdf) | Documento do item 1 da entrega final |

Para gerar os PDFs 01 a 05 de novo, na raiz do projeto:

```powershell
python Documentacao-Geral/pdfs/gerar_pdfs.py
```

O PDF 06 vem do `.docx` em [entregas/](../entregas), exportado pelo Word.
