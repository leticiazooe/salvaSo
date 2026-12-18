<p align="center">
  <img src="assets/salvaso-icone-escuro.png" alt="Ícone SalvaSó" width="96">
</p>

<h1 align="center">SalvaSó</h1>
<p align="center"><strong>Capture tudo. Guarde só o necessário.</strong></p>
<p align="center">Utilitário desktop para Windows · Python · versão 0.1.0 (MVP)</p>

## Sobre o projeto

Capturas de tela são úteis para compartilhar informações rapidamente, mas salvá-las todas em uma pasta gera acúmulo de imagens que não precisam ser armazenadas permanentemente.

O **SalvaSó** é um aplicativo residente na bandeja do Windows que separa capturas temporárias de arquivos definitivos. O usuário decide, pelo atalho acionado, o que deseja guardar. O processamento é local e não exige conta, servidor ou banco de dados.

## Objetivos

- Diminuir o acúmulo de capturas descartáveis.
- Permitir capturar e colar imagens rapidamente sem abrir um editor.
- Guardar apenas os prints relevantes na pasta escolhida.
- Automatizar a remoção de arquivos temporários por prazo de retenção.
- Oferecer uma experiência discreta, com atalhos e execução em segundo plano.

## Funcionalidades

| Recurso | Comportamento |
|---|---|
| Captura temporária | Salva PNG em uma pasta local temporária e tenta copiar a imagem para a área de transferência. |
| Captura definitiva | Salva PNG na pasta configurada e tenta copiar para a área de transferência. |
| Recorte | Seleciona uma região arrastando o mouse; Esc cancela. |
| Tela inteira | Captura a área de trabalho virtual. |
| Retenção | 24 horas por padrão, ajustável de 1 a 720 horas. |
| Recuperação | Permite salvar uma cópia do último temporário na pasta definitiva. |
| Bandeja | Configurações, capturas, pastas, limpeza e saída. |
| Inicialização | Opção de iniciar automaticamente com o Windows. |

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.10+ | Lógica, controle do aplicativo e persistência. |
| Tkinter / ttk | Interface de configuração e seleção de região. |
| Pillow | Captura de tela, tratamento de imagens e PNG. |
| pystray | Ícone e menu na bandeja do sistema. |
| ctypes / Win32 API | Registro de atalhos globais, clipboard, DPI e instância única. |
| winreg | Inicialização automática no perfil do usuário. |
| JSON | Persistência das preferências locais. |
| unittest | Testes unitários das funcionalidades independentes do Windows. |

## Instalação

**Pré-requisito:** Windows 10/11 e Python 3.10 ou superior, com Tkinter e pip. A primeira instalação requer internet para obter dependências.

1. Baixe o código pelo botão **Code → Download ZIP** ou clone o repositório.
2. Extraia os arquivos em uma pasta permanente.
3. Execute `Instalar.bat`.
4. Localize o ícone SalvaSó próximo ao relógio e abra **Configurações**.
5. Para abrir novamente, execute `Iniciar.bat`.

Não é necessário administrador. Ainda não há instalador EXE compilado.

## Como usar

| Atalho inicial | Ação |
|---|---|
| Ctrl + Alt + T | Captura temporária. |
| Ctrl + Alt + S | Captura definitiva. |
| Ctrl + V | Cola a imagem copiada em um aplicativo compatível. |
| Esc | Cancela o recorte. |

Os atalhos são configuráveis. Se houver conflito, a interface informa que a combinação está indisponível. O SalvaSó não intercepta atalhos reservados do sistema; Win + Shift + S pertence à ferramenta nativa do Windows.

As capturas temporárias ficam em `%LOCALAPPDATA%\SalvaSo\temporarios`. A limpeza acontece na inicialização e a cada minuto enquanto o app estiver aberto. A pasta definitiva inicialmente é `Pictures\SalvaSo` dentro do perfil do usuário. O destino é personalizável.

## Prints e identidade visual

As imagens a seguir são **prévias ilustrativas da interface**, não capturas de uma execução validada em Windows.

![Prévia das configurações do SalvaSó](docs/images/configuracoes.png)

![Prévia do fluxo de recorte e bandeja](docs/images/fluxo.png)

Identidade: petróleo, verde menta, marfim e tipografia Segoe UI. Os ícones originais estão em [assets](assets/).

## Resultados desta versão

- Cinco testes unitários executados com sucesso em Python 3.12 no Linux.
- Sintaxe dos módulos e scripts Python validada.
- Atalhos, normalização de recorte e limpeza de arquivos temporários cobertos por testes unitários.
- **Pendente:** teste integrado no Windows (captura, bandeja, clipboard, monitores, DPI e inicialização automática).

O MVP demonstra a lógica de separação e retenção. Não há medição de economia de espaço, desempenho, tempo economizado ou adoção real; esses indicadores dependem de validação prática.

## Estrutura do repositório

```text
salvaSo/
├── assets/                 # Ícones e guia de identidade
├── docs/
│   ├── images/             # Prévias ilustrativas
│   ├── ARQUITETURA.md
│   └── VALIDACAO.md
├── src/
│   ├── core.py             # Regras independentes do Windows
│   └── salvaso.pyw         # Integração Win32 e interface
├── tests/
│   └── test_core.py
├── requirements.txt
├── Instalar.bat
├── Iniciar.bat
├── Desativar_inicio_automatico.bat
├── CHANGELOG.md
└── README.md
```

## Testes e continuidade

```bash
python -m unittest discover -s tests -v
python -m py_compile src/core.py src/salvaso.pyw tests/test_core.py
```

- [Arquitetura e decisões técnicas](docs/ARQUITETURA.md)
- [Resultados e roteiro de validação](docs/VALIDACAO.md)
- [Histórico de versões](CHANGELOG.md)

**Autoria:** Letícia Vitória da Silva.  
**Estágio:** MVP, versão 0.1.0; licença de distribuição ainda não definida.
