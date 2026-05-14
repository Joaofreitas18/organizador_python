# =========================================
# ORGANIZADOR AUTOMÁTICO DE ARQUIVOS
# =========================================

from __future__ import annotations

import difflib
import queue
import shutil
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import customtkinter as ctk

# =========================================
# TEMA
# =========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# =========================================
# TABELA DE EXTENSÕES
# =========================================

EXTENSOES: dict[str, str] = {
    # Imagens
    ".png": "imagens",
    ".jpg": "imagens",
    ".jpeg": "imagens",
    ".gif": "imagens",
    ".webp": "imagens",
    ".svg": "imagens",
    ".bmp": "imagens",
    ".tiff": "imagens",
    # Vídeos
    ".mp4": "videos",
    ".mov": "videos",
    ".avi": "videos",
    ".mkv": "videos",
    ".webm": "videos",
    # Áudio
    ".mp3": "musicas",
    ".wav": "musicas",
    ".m4a": "musicas",
    ".flac": "musicas",
    ".ogg": "musicas",
    # Planilhas
    ".xlsx": "planilhas",
    ".xls": "planilhas",
    ".csv": "planilhas",
    ".ods": "planilhas",
    # Documentos
    ".pdf": "documentos",
    ".docx": "documentos",
    ".doc": "documentos",
    ".txt": "documentos",
    ".odt": "documentos",
    ".pptx": "documentos",
    ".ppt": "documentos",
    # Código
    ".py": "codigo",
    ".js": "codigo",
    ".ts": "codigo",
    ".html": "codigo",
    ".css": "codigo",
    ".json": "codigo",
    ".xml": "codigo",
    ".yaml": "codigo",
    ".yml": "codigo",
    ".sh": "codigo",
    ".bat": "codigo",
    # Instaladores
    ".exe": "instaladores",
    ".msi": "instaladores",
    ".dmg": "instaladores",
    ".deb": "instaladores",
    ".rpm": "instaladores",
    # Compactados
    ".zip": "compactados",
    ".rar": "compactados",
    ".7z": "compactados",
    ".tar": "compactados",
    ".gz": "compactados",
    # Design / Arte
    ".ase": "pixel_art",
    ".aseprite": "pixel_art",
    ".psd": "design",
    ".ai": "design",
    ".fig": "design",
    # Fontes
    ".ttf": "fontes",
    ".otf": "fontes",
    ".woff": "fontes",
    ".woff2": "fontes",
}

# =========================================
# ALIASES DE PASTAS
# Mapeia variações comuns (PT/EN/maiúsculas)
# para o nome canônico usado em EXTENSOES.
# =========================================

ALIASES: dict[str, str] = {
    # instaladores
    "installs":      "instaladores",
    "installers":    "instaladores",
    "instalador":    "instaladores",
    "installer":     "instaladores",
    "programas":     "instaladores",
    "programs":      "instaladores",
    "setup":         "instaladores",
    "setups":        "instaladores",
    # imagens
    "images":        "imagens",
    "image":         "imagens",
    "imagem":        "imagens",
    "fotos":         "imagens",
    "photos":        "imagens",
    "pictures":      "imagens",
    "pics":          "imagens",
    # videos
    "video":         "videos",
    "videos":        "videos",
    "filmes":        "videos",
    "movies":        "videos",
    "clips":         "videos",
    # musicas
    "music":         "musicas",
    "musica":        "musicas",
    "audio":         "musicas",
    "audios":        "musicas",
    "sounds":        "musicas",
    "sons":          "musicas",
    # documentos
    "documents":     "documentos",
    "document":      "documentos",
    "documento":     "documentos",
    "docs":          "documentos",
    "arquivos":      "documentos",
    "files":         "documentos",
    # planilhas
    "spreadsheets":  "planilhas",
    "spreadsheet":   "planilhas",
    "planilha":      "planilhas",
    "tabelas":       "planilhas",
    "tables":        "planilhas",
    # compactados
    "compressed":    "compactados",
    "archives":      "compactados",
    "archive":       "compactados",
    "zips":          "compactados",
    # codigo
    "code":          "codigo",
    "codes":         "codigo",
    "scripts":       "codigo",
    "dev":           "codigo",
    # fontes
    "fonts":         "fontes",
    "font":          "fontes",
    "tipografia":    "fontes",
    # design
    "designs":       "design",
    "arte":          "design",
    "art":           "design",
    "assets":        "design",
    # pixel_art
    "pixel":         "pixel_art",
    "sprites":       "pixel_art",
    "pixelart":      "pixel_art",
}

# Limiar de similaridade para detecção automática (0.0 a 1.0).
# 0.75 é conservador: evita falsos positivos como "videos" ↔ "audios".
LIMIAR_SIMILARIDADE = 0.75


def resolver_pasta(pasta_raiz: Path, categoria: str) -> Path:
    """
    Retorna o Path correto para a categoria, reaproveitando
    pastas existentes com nomes alternativos.

    Ordem de prioridade:
      1. Pasta canônica já existe  → usa ela.
      2. Alias fixo encontrado     → usa a pasta com esse nome.
      3. Similaridade alta         → usa a pasta mais próxima.
      4. Nenhuma correspondência   → retorna a pasta canônica (será criada).
    """
    # 1. Canônica já existe
    canonico = pasta_raiz / categoria
    if canonico.exists():
        return canonico

    # Subpastas existentes (só diretórios, ignora arquivos)
    existentes = [p for p in pasta_raiz.iterdir() if p.is_dir()]
    nomes_lower = {p.name.lower(): p for p in existentes}

    # 2. Aliases fixos
    for nome, alvo in nomes_lower.items():
        if ALIASES.get(nome) == categoria:
            return alvo

    # 3. Similaridade via difflib
    melhor_match = difflib.get_close_matches(
        categoria,
        nomes_lower.keys(),
        n=1,
        cutoff=LIMIAR_SIMILARIDADE,
    )
    if melhor_match:
        return nomes_lower[melhor_match[0]]

    # 4. Nenhuma encontrada — retorna canônica para ser criada
    return canonico


# =========================================
# EVENTOS DE PROGRESSO
# =========================================

@dataclass
class EventoProgresso:
    tipo: str          # "arquivo" | "erro" | "fim"
    mensagem: str = ""
    movidos: int = 0
    total: int = 0
    erros: int = 0


# =========================================
# NÚCLEO DO ORGANIZADOR
# =========================================

@dataclass
class ResultadoOrganizacao:
    movidos: int = 0
    erros: int = 0
    tempo: float = 0.0
    contagem: dict[str, int] = field(default_factory=dict)
    falhas: list[str] = field(default_factory=list)


class Organizador:

    def __init__(self, pasta: Path, fila: queue.Queue):
        self.pasta = pasta
        self.fila = fila

    def _caminho_sem_conflito(self, destino: Path) -> Path:
        if not destino.exists():
            return destino
        n = 1
        while True:
            candidato = destino.parent / f"{destino.stem} ({n}){destino.suffix}"
            if not candidato.exists():
                return candidato
            n += 1

    def _arquivos_para_mover(self) -> list[Path]:
        return [
            f for f in self.pasta.iterdir()
            if f.is_file()
            and not f.name.startswith(".")
            and f.suffix.lower() in EXTENSOES
        ]

    def executar(self) -> None:
        inicio = time.time()
        resultado = ResultadoOrganizacao()

        arquivos = self._arquivos_para_mover()
        total = len(arquivos)

        for arquivo in arquivos:
            extensao = arquivo.suffix.lower()
            pasta_destino = EXTENSOES[extensao]
            diretorio = resolver_pasta(self.pasta, pasta_destino)
            diretorio.mkdir(exist_ok=True)

            try:
                caminho_final = self._caminho_sem_conflito(diretorio / arquivo.name)
                shutil.move(str(arquivo), str(caminho_final))

                resultado.movidos += 1
                resultado.contagem[pasta_destino] = resultado.contagem.get(pasta_destino, 0) + 1

                self.fila.put(EventoProgresso(
                    tipo="arquivo",
                    mensagem=f"{arquivo.name}  →  {diretorio.name}/",
                    movidos=resultado.movidos,
                    total=total,
                ))

            except (PermissionError, OSError, shutil.Error) as e:
                resultado.erros += 1
                falha = f"ERRO: {arquivo.name} — {e}"
                resultado.falhas.append(falha)
                self.fila.put(EventoProgresso(
                    tipo="erro",
                    mensagem=falha,
                    movidos=resultado.movidos,
                    total=total,
                    erros=resultado.erros,
                ))

        resultado.tempo = time.time() - inicio
        self.fila.put(EventoProgresso(
            tipo="fim",
            mensagem=self._resumo(resultado),
            movidos=resultado.movidos,
            total=total,
            erros=resultado.erros,
        ))

    @staticmethod
    def _resumo(r: ResultadoOrganizacao) -> str:
        linhas = [f"Concluído em {r.tempo:.2f}s  |  {r.movidos} arquivo(s) movido(s)"]
        if r.contagem:
            linhas.append("")
            for cat, qtd in sorted(r.contagem.items(), key=lambda x: -x[1]):
                linhas.append(f"  {cat}: {qtd}")
        if r.erros:
            linhas.append(f"\n  {r.erros} erro(s) — veja o log acima.")
        return "\n".join(linhas)


# =========================================
# JANELA PRINCIPAL
# =========================================

class Janela(ctk.CTk):

    LARGURA = 560
    ALTURA  = 480

    def __init__(self):
        super().__init__()

        self.title("Organizador de Arquivos")
        self.geometry(f"{self.LARGURA}x{self.ALTURA}")
        self.resizable(False, False)
        self._center()

        self._fila: queue.Queue = queue.Queue()
        self._pasta: Path | None = None
        self._rodando = False

        self._montar_ui()

    def _center(self) -> None:
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - self.LARGURA) // 2
        y = (self.winfo_screenheight() - self.ALTURA)  // 2
        self.geometry(f"+{x}+{y}")

    # ── UI ────────────────────────────────

    def _montar_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Título
        ctk.CTkLabel(
            self, text="Organizador de Arquivos",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=24, pady=(24, 4), sticky="w")

        ctk.CTkLabel(
            self,
            text="Selecione uma pasta e organize os arquivos por tipo automaticamente.",
            font=ctk.CTkFont(size=12),
            text_color="gray",
        ).grid(row=1, column=0, padx=24, pady=(0, 16), sticky="w")

        # Seleção de pasta
        frame_pasta = ctk.CTkFrame(self, fg_color="transparent")
        frame_pasta.grid(row=2, column=0, padx=24, sticky="ew")
        frame_pasta.grid_columnconfigure(0, weight=1)

        self.campo_pasta = ctk.CTkEntry(
            frame_pasta,
            placeholder_text="Nenhuma pasta selecionada...",
            height=36,
        )
        self.campo_pasta.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            frame_pasta, text="Escolher", width=90, height=36,
            command=self._escolher_pasta,
        ).grid(row=0, column=1)

        # Log
        self.log = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family="Courier New", size=11),
            state="disabled",
            wrap="word",
        )
        self.log.grid(row=3, column=0, padx=24, pady=16, sticky="nsew")

        # Barra de progresso
        self.barra = ctk.CTkProgressBar(self, height=8)
        self.barra.set(0)
        self.barra.grid(row=4, column=0, padx=24, sticky="ew")

        # Status
        self.lbl_status = ctk.CTkLabel(
            self, text="Pronto.", font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.lbl_status.grid(row=5, column=0, padx=24, pady=(6, 0), sticky="w")

        # Botão executar
        self.btn_executar = ctk.CTkButton(
            self, text="Organizar", height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._iniciar,
            state="disabled",
        )
        self.btn_executar.grid(row=6, column=0, padx=24, pady=(12, 24), sticky="ew")

    # ── Ações ─────────────────────────────

    def _escolher_pasta(self) -> None:
        pasta = ctk.filedialog.askdirectory(title="Selecionar pasta para organizar")
        if pasta:
            self._pasta = Path(pasta)
            self.campo_pasta.delete(0, "end")
            self.campo_pasta.insert(0, str(self._pasta))
            self.btn_executar.configure(state="normal")

    def _iniciar(self) -> None:
        if self._rodando or not self._pasta:
            return

        self._rodando = True
        self._limpar_log()
        self.barra.set(0)
        self.barra.configure(mode="indeterminate")
        self.barra.start()
        self.btn_executar.configure(state="disabled", text="Organizando...")
        self._atualizar_status("Iniciando...")

        def tarefa():
            Organizador(self._pasta, self._fila).executar()

        threading.Thread(target=tarefa, daemon=True).start()
        self._processar_fila()

    def _processar_fila(self) -> None:
        try:
            while True:
                evento: EventoProgresso = self._fila.get_nowait()

                if evento.tipo == "arquivo":
                    self._log(f"✓  {evento.mensagem}")
                    if evento.total > 0:
                        self.barra.stop()
                        self.barra.configure(mode="determinate")
                        self.barra.set(evento.movidos / evento.total)
                    self._atualizar_status(
                        f"{evento.movidos}/{evento.total} arquivo(s) processado(s)"
                    )

                elif evento.tipo == "erro":
                    self._log(evento.mensagem)

                elif evento.tipo == "fim":
                    self.barra.stop()
                    self.barra.configure(mode="determinate")
                    self.barra.set(1)
                    self._log("\n" + evento.mensagem)
                    self._atualizar_status("Concluído.")
                    self.btn_executar.configure(state="normal", text="Organizar novamente")
                    self._rodando = False
                    return

        except queue.Empty:
            pass

        if self._rodando:
            self.after(50, self._processar_fila)

    # ── Helpers ───────────────────────────

    def _log(self, texto: str) -> None:
        self.log.configure(state="normal")
        self.log.insert("end", texto + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _limpar_log(self) -> None:
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def _atualizar_status(self, texto: str) -> None:
        self.lbl_status.configure(text=texto)


# =========================================
# PONTO DE ENTRADA
# =========================================

if __name__ == "__main__":
    app = Janela()
    app.mainloop()