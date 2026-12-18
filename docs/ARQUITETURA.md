# Arquitetura técnica

SalvaSó é um aplicativo desktop local, sem backend ou API externa.

## Componentes

- `src/core.py`: configuração JSON, parsing de atalhos, nomes de PNG, listagem/expiração de temporários e geometria de recorte.
- `src/salvaso.pyw`: janela Tkinter, overlay de seleção, captura Pillow, clipboard Win32, serviço de hotkeys e menu pystray.
- `tests/test_core.py`: testes das regras puras.

## Fluxo de captura

1. O usuário aciona um atalho global ou um item da bandeja.
2. A ação é enviada à fila do loop principal do Tkinter.
3. Pillow captura a área de trabalho virtual. No modo região, o overlay mostra uma prévia congelada e permite selecionar um retângulo.
4. O recorte é salvo como PNG com data, hora e sufixo aleatório.
5. O aplicativo tenta copiar a imagem ao clipboard no formato CF_DIB e notifica o resultado.
6. Para temporários, a rotina de manutenção exclui apenas os PNG com padrão de nome gerado pelo programa que ultrapassaram a retenção.

## Persistência

| Caminho | Finalidade |
|---|---|
| %LOCALAPPDATA%\SalvaSo\config.json | Preferências |
| %LOCALAPPDATA%\SalvaSo\temporarios | Capturas temporárias |
| %LOCALAPPDATA%\SalvaSo\SalvaSo.log | Diagnóstico |
| Pictures\SalvaSo | Destino definitivo inicial |

O registro de inicialização automática utiliza HKCU, não uma configuração global do computador. O programa não envia capturas para serviços externos. O histórico do clipboard do Windows não é apagado pelo aplicativo. A limpeza não é apagamento forense seguro e só ocorre enquanto o utilitário está executando.

## Decisões

- Dois atalhos independentes reduzem cliques para distinguir capturas temporárias e definitivas.
- Registro nativo de hotkey em vez de interceptação geral de teclado.
- Arquivos PNG e JSON eliminam a necessidade de banco de dados no MVP.
- A captura não precisa de privilégios administrativos.
- Identidade: SalvaSó; o protótipo anterior PrintFlow utilizava outra pasta e entrada de inicialização. As configurações e temporários antigos não são migrados. Desative a inicialização do PrintFlow antes de instalar esta versão para evitar conflito.

## Limitações

Ainda não foram verificados em Windows: múltiplos monitores com escala diferente, captura de janelas protegidas, atalhos registrados por terceiros, integrações do clipboard e comportamentos da bandeja. Prévias da documentação não são evidência de funcionamento integrado.
