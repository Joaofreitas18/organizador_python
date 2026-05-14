# Organizador Automático de Arquivos

Aplicação desenvolvida em Python para organizar arquivos automaticamente em qualquer diretório escolhido pelo usuário, separando os arquivos em categorias com base na extensão.

O sistema foi criado com foco em automação, produtividade e organização de arquivos locais, utilizando interface gráfica moderna com `CustomTkinter`.

---

## Funcionalidades

- Seleção personalizada da pasta a ser organizada
- Organização automática por categorias
- Criação automática das pastas de destino
- Reaproveitamento inteligente de pastas existentes
- Detecção de nomes similares de diretórios
- Interface gráfica moderna desenvolvida com `CustomTkinter`
- Barra de progresso em tempo real
- Sistema de logs integrado
- Prevenção contra sobrescrita de arquivos
- Execução em thread separada para evitar travamentos
- Compatível com geração de executável `.exe`
- Suporte a múltiplos formatos de arquivos

---

## Categorias Suportadas

| Categoria      | Extensões |
|----------------|-----------|
| Imagens        | `.png` `.jpg` `.jpeg` `.gif` `.webp` `.svg` `.bmp` `.tiff` |
| Vídeos         | `.mp4` `.mov` `.avi` `.mkv` `.webm` |
| Músicas        | `.mp3` `.wav` `.m4a` `.flac` `.ogg` |
| Planilhas      | `.xlsx` `.xls` `.csv` `.ods` |
| Documentos     | `.pdf` `.docx` `.doc` `.txt` `.odt` `.pptx` `.ppt` |
| Código         | `.py` `.js` `.ts` `.html` `.css` `.json` `.xml` `.yaml` `.yml` `.sh` `.bat` |
| Instaladores   | `.exe` `.msi` `.dmg` `.deb` `.rpm` |
| Compactados    | `.zip` `.rar` `.7z` `.tar` `.gz` |
| Pixel Art      | `.ase` `.aseprite` |
| Design         | `.psd` `.ai` `.fig` |
| Fontes         | `.ttf` `.otf` `.woff` `.woff2` |

---

## Estrutura Gerada

```text
PastaSelecionada/
│
├── imagens/
├── videos/
├── musicas/
├── planilhas/
├── documentos/
├── codigo/
├── instaladores/
├── compactados/
├── pixel_art/
├── design/
└── fontes/
```

---

## Sistema Inteligente de Pastas

O organizador possui um sistema de reconhecimento automático de diretórios já existentes.

Exemplos:

| Pasta Encontrada | Categoria Utilizada |
|------------------|--------------------|
| `images/`        | `imagens/` |
| `docs/`          | `documentos/` |
| `music/`         | `musicas/` |
| `code/`          | `codigo/` |
| `fonts/`         | `fontes/` |

O sistema também utiliza similaridade textual com `difflib` para detectar nomes parecidos automaticamente.

---

## Tecnologias Utilizadas

- Python
- CustomTkinter
- Pathlib
- Threading
- Dataclasses
- Queue
- Difflib
- Shutil

---

## Requisitos

- Python 3.10 ou superior

Instale as dependências:

```bash
pip install customtkinter
```

---

## Como Executar

Clone o projeto:

```bash
git clone https://github.com/seu-usuario/organizador-de-arquivos.git
```

Entre na pasta:

```bash
cd organizacao
```

Execute:

```bash
python main.py
```

---

## Estrutura do Projeto

```text
organizacao/
│
├── .vscode/
├── build/
├── dist/
│
├── .gitignore
├── main.py
├── main.spec
├── README.md
└── requirements.txt
```

---

## Estrutura Interna do Código

```text
main.py
│
├── EXTENSOES
│   └── Tabela principal de categorias
│
├── ALIASES
│   └── Mapeamento inteligente de nomes de pastas
│
├── resolver_pasta()
│   └── Reutiliza diretórios existentes
│
├── EventoProgresso
│   └── Eventos de atualização da interface
│
├── ResultadoOrganizacao
│   └── Estatísticas da execução
│
├── class Organizador
│   ├── _caminho_sem_conflito()
│   ├── _arquivos_para_mover()
│   ├── executar()
│   └── _resumo()
│
└── class Janela
    ├── _montar_ui()
    ├── _escolher_pasta()
    ├── _iniciar()
    ├── _processar_fila()
    ├── _log()
    ├── _limpar_log()
    └── _atualizar_status()
```

---

## Exemplo de Saída

```text
✓  foto.png  →  imagens/
✓  relatorio.pdf  →  documentos/
✓  codigo.py  →  codigo/
✓  setup.exe  →  instaladores/

Concluído em 0.42s  |  18 arquivo(s) movido(s)

  imagens: 5
  documentos: 4
  codigo: 3
  musicas: 2
```

---

## Detalhes Técnicos

- Caminhos gerenciados com `pathlib.Path`
- Interface responsiva utilizando `CustomTkinter`
- Processamento assíncrono com `threading`
- Comunicação segura entre threads com `queue.Queue`
- Tratamento de erros com `try/except`
- Prevenção automática contra conflitos de nomes
- Sistema de aliases para reutilização de pastas existentes
- Similaridade textual utilizando `difflib.get_close_matches`

---

## Gerando Executável

Instale o PyInstaller:

```bash
pip install pyinstaller
```

Gere o executável:

```bash
pyinstaller --onefile --windowed main.py
```

O executável será criado em:

```text
dist/main.exe
```

---

## Melhorias Futuras

- Suporte a arrastar e soltar arquivos
- Histórico de movimentações
- Monitoramento automático de diretórios
- Filtros personalizados
- Configuração de categorias pela interface
- Tema claro/escuro dinâmico
- Exportação de logs
- Sistema de desfazer organização

---

## Licença

Projeto desenvolvido para fins de estudo, automação e produtividade pessoal.