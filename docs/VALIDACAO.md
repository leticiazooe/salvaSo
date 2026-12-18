# Validação e resultados

## Evidências técnicas

Ambiente disponível: Python 3.12 no Linux. Executados:

- `python -m unittest discover -s tests -v`
- `python -m py_compile src/core.py src/salvaso.pyw tests/test_core.py`

| Caso | Resultado |
|---|---|
| Interpretar atalhos válidos e rejeitar inválidos | Aprovado |
| Rejeitar atalhos duplicados | Aprovado |
| Normalizar recorte invertido e limitar dimensões | Aprovado |
| Rejeitar prazo de retenção inferior ao permitido | Aprovado |
| Remover temporários expirados e preservar arquivos não gerenciados | Aprovado |

Total: cinco testes unitários aprovados. O teste de sintaxe não executa a integração Win32.

## Roteiro de teste em Windows (pendente)

- [ ] Instalar em uma pasta com espaços e abrir sem administrador.
- [ ] Registrar os dois atalhos configurados.
- [ ] Capturar uma região e colar em um aplicativo compatível.
- [ ] Capturar a tela inteira.
- [ ] Verificar a criação de arquivo temporário e definitivo nas pastas corretas.
- [ ] Converter o último temporário em definitivo.
- [ ] Validar exclusão por retenção e preservar o definitivo.
- [ ] Cancelar captura com Esc e clique direito.
- [ ] Validar captura em dois monitores e diferentes escalas.
- [ ] Testar alteração de atalhos ocupados e persistência.
- [ ] Testar início automático e sua desativação.
- [ ] Confirmar saída e liberação dos atalhos.

## Métricas futuras

Para validar o benefício em uso real: contar capturas temporárias e definitivas (sem registrar seu conteúdo), estimar espaço recuperado após retenção e comparar o tempo por captura. Não foram coletados dados de usuários nesta versão. Não há métricas de economia ou desempenho medidas.
