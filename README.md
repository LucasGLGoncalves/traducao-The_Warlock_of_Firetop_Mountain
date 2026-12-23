# The Warlock of Firetop Mountain em português (PT-BR)

Tradução não oficial, feita por fã, do jogo **The Warlock of Firetop Mountain** (Tin Man Games) para português do Brasil.

> **Looking for another language?** This repository is only for Brazilian Portuguese. For **Français, Español, Deutsch** and **Português (Portugal)**, go to the **[multi-language translation](https://github.com/LucasGLGoncalves/multi_language_translation-The_Warlock_of_Firetop_Mountain)**.

*[English below](#english): how to install, and how to translate the game into your own language.*

## O que está traduzido

- A aventura inteira: 9.695 trechos de texto, com as histórias de todos os heróis
- Itens, golpes, inimigos, conquistas e biografias
- Menus, tutoriais e mensagens de combate

Continuam em inglês os textos desenhados em imagens, as notícias que o jogo baixa da internet e os títulos dos livros da série.

## Como instalar

Você precisa ter o jogo na Steam, no Windows. Este repositório traz só um patch de cerca de 2 MB, que se aplica sobre a sua cópia.

1. Abra o jogo uma vez até o menu e feche. Isso cria a pasta `Documents`, que a tradução usa.
2. Aqui no GitHub, clique em **Code > Download ZIP** e extraia tudo.
3. Dê dois cliques em `instalar.bat`. Ele procura o jogo sozinho. Se não achar, pede o caminho da pasta.
4. Abra o jogo pela Steam.

O instalador confere a versão dos arquivos antes de mexer em qualquer coisa e guarda os originais em `backup_traducao_ptbr`, na pasta do jogo.

**Para voltar ao inglês**, use `desinstalar.bat`.

## Outros idiomas

Este repositório tem só o português do Brasil. Para jogar em francês, espanhol, alemão ou português de Portugal, use o [repositório multilíngue](https://github.com/LucasGLGoncalves/multi_language_translation-The_Warlock_of_Firetop_Mountain) (em inglês). Ele também inclui o português do Brasil e permite trocar de idioma quando quiser.

Se você já instalou esta tradução, não precisa desinstalar: siga as instruções de lá. Depois disso, para voltar ao inglês, use o `ENGLISH-ORIGINAL.bat` do multilíngue em vez do `desinstalar.bat`.

## Problemas comuns

| Mensagem ou situação | O que fazer |
|---|---|
| "falta Documents/..." | Abra o jogo uma vez pela Steam, feche e tente de novo. |
| "é de outra versão do jogo, ou já foi modificado" | Na Steam, use **Propriedades > Arquivos instalados > Verificar integridade**. Se continuar, o jogo foi atualizado e o patch precisa ser refeito. Abra uma issue. |
| O jogo voltou ao inglês | A verificação de integridade restaura os originais. Rode `instalar.bat` de novo. |

## Encontrou um erro?

Abra uma [issue](https://github.com/LucasGLGoncalves/traducao-The_Warlock_of_Firetop_Mountain/issues) com um print e, se puder, o número da seção. Texto cortado, frase estranha e erro de digitação: tudo ajuda. A tradução foi feita com ajuda de IA (Claude), e a história ainda não foi toda revisada dentro do jogo.

Os textos ficam em [`traducao/pt-BR`](traducao/pt-BR) e também aceitam pull requests.

## Traduzir para outro idioma

Antes de começar, veja se o seu idioma já está no [repositório multilíngue](https://github.com/LucasGLGoncalves/multi_language_translation-The_Warlock_of_Firetop_Mountain). Se não estiver, as instruções estão em inglês, na seção [Translate the game into your language](#translate-the-game-into-your-language).

---

## English

Unofficial fan translation of **The Warlock of Firetop Mountain** (Tin Man Games) into Brazilian Portuguese. The repository contains a patch of about 2 MB, not the game. You need your own Steam copy on Windows.

**Install:** run the game once and close it, download this repository as a ZIP, extract it and run `instalar.bat`. **Uninstall:** run `desinstalar.bat`. Original files are backed up to `backup_traducao_ptbr` in the game folder.

**Other languages:** French, Spanish, German and European Portuguese are in the [multi-language repository](https://github.com/LucasGLGoncalves/multi_language_translation-The_Warlock_of_Firetop_Mountain). It also includes Brazilian Portuguese and lets you switch languages at any time. If you already installed this translation, you do not need to uninstall it first. Afterwards, use `ENGLISH-ORIGINAL.bat` from that repository, not `desinstalar.bat`, to go back to English.

### Translate the game into your language

To add a new language, please use the [multi-language repository](https://github.com/LucasGLGoncalves/multi_language_translation-The_Warlock_of_Firetop_Mountain#add-a-new-language), which has the same tools with English names. The steps below are for this repository.

The same tools work for other languages. You need Python 3.10+, the .NET 8 SDK and an **unmodified** copy of the game that has been run at least once.

```
pip install UnityPy TypeTreeGeneratorAPI
cd ferramentas
python extrair.py "C:/path/to/The Warlock of Firetop Mountain" original
```

This writes the English text from your copy to `original/`. Copy those files to `traducao/<your-language>/`, add `codigo.txt` and `palavras.txt` from `traducao/pt-BR`, and translate:

| File | Contents | Format |
|---|---|---|
| `livro.txt` | The whole adventure | `id\|translation` |
| `meta.txt` | Items, moves, achievements, biographies | `id.field\|translation` |
| `config.txt` | Tutorials and system messages | `key\|translation` |
| `interface.txt` | Buttons and labels | `English\|translation` |
| `nomes.txt` | Enemies, moves in battle, map names | `English\|translation` |
| `codigo.txt` | Text inside the game code | `Class\|English\|translation` |
| `palavras.txt` | Compass directions and stat names | `English\|translation` |

Lines missing from `livro.txt` stay in English, so you can test early. Then build the files:

```
python montar.py "C:/path/to/The Warlock of Firetop Mountain" ../traducao/<your-language> saida
```

The translated files are written to `saida/`, with the same folder structure as the game. Back up the originals, then copy them over. To generate a small patch like this one, run `powershell -File gerar_patch.ps1 "<game folder>" saida`. It replaces the contents of `patch/`.

**Rules that keep the game working**

- Keep tags (`<b>`, `<i>`, `<thought>`), variables (`<insert>`, `<name>`) and `\n` exactly as they are.
- In `config.txt`, leave IDs, colors, file names and number lists alone. Delete the lines you do not translate. In particular, never translate values such as `Skill`, `Stamina` and `Luck` in the `... statid` keys.
- In `location display names`, translate only what comes after each `:`, and do not add `,` or `:`.
- Do not use `:` in achievement names.
- The large decorated first letter has no accents. If a paragraph starts with one, use an unaccented letter.
- Do not translate placeholders such as `This section appears to be blank`.
- The fonts cover Western European accents. Other alphabets need a font replacement, which these tools do not do.

Please do not publish the `original/` folder or complete game files, only your translation and the patch.

## Aviso / Disclaimer

Projeto de fã, sem fins lucrativos e sem vínculo com a Tin Man Games, Steve Jackson ou Ian Livingstone. *Fighting Fantasy* e *The Warlock of Firetop Mountain* pertencem aos seus donos. / Non-commercial fan project, not affiliated with or endorsed by the rights holders.
