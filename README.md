# CV Desenho

Aplicação de desenho em tempo real que utiliza a câmera do computador, OpenCV e MediaPipe. Levante o dedo indicador para desenhar sobre a imagem da câmera e use os controles visuais ou atalhos de teclado.

## Funcionalidades

- Detecção de uma mão em tempo real.
- Desenho com o dedo indicador.
- Pincel com seis cores.
- Borracha com espessura fixa.
- Limpeza da tela.
- Salvamento das imagens em PNG.
- Indicador de FPS.
- Controles visuais por gestos na barra superior.

## Como funciona

O programa captura os frames da webcam, converte a imagem para RGB e envia o resultado ao MediaPipe Hands. A ponta do dedo indicador é identificada pelo ponto 8 da mão. Quando somente esse dedo está levantado, o programa desenha no canvas.

O desenho é combinado com a imagem da câmera e exibido em uma janela do OpenCV.

## Requisitos

- Windows 10 ou 11.
- Python 3.10, 3.11 ou 3.12.
- Webcam disponível.
- Permissão do Windows para acesso à câmera.

## Instalação

Abra o PowerShell na pasta do projeto e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Executando

Com o ambiente virtual ativo:

```powershell
python main.py
```

Permita o acesso à câmera caso o Windows solicite. A janela será fechada ao pressionar `Q`.

## Controles

### Gestos

- **Dedo indicador levantado:** desenha com o pincel ou borracha.
- **Índice + médio levantados:** pausa temporariamente o desenho.
- **Barra superior:** use o indicador para selecionar pincel, borracha, limpar, salvar ou trocar a cor.

### Teclado

| Tecla | Função |
|---|---|
| `B` | Selecionar pincel |
| `E` | Selecionar borracha |
| `C` | Limpar o desenho |
| `S` | Salvar o desenho |
| `+` ou `=` | Aumentar espessura do pincel |
| `-` | Diminuir espessura do pincel |
| `Q` | Sair do programa |

## Salvamento das imagens

Os desenhos são salvos na pasta do projeto no seguinte formato:

```text
desenho_AAAAmmDD_HHMMSS.png
```

Exemplo:

```text
desenho_20261208_143025.png
```

O nome inclui ano, mês, dia, hora, minuto e segundo para evitar sobrescrição.

## Estrutura do projeto

```text
CV DESENHO/
├── main.py          # Captura da câmera, gestos, interface e desenho
├── requirements.txt # Dependências Python
├── README.md        # Documentação do projeto
└── .gitignore       # Arquivos ignorados pelo Git
```

## Dependências

- `opencv-python`: captura da câmera, desenho e interface gráfica.
- `mediapipe`: detecção das mãos e pontos de referência.
- `numpy`: manipulação dos buffers de imagem.

## Solução de problemas

### A câmera não abre

- Feche aplicativos que estejam usando a câmera.
- Verifique se o dispositivo está conectado.
- Confirme as permissões de câmera em **Configurações > Privacidade e segurança > Câmera**.
- Teste se a câmera aparece no Gerenciador de Dispositivos.

### Nenhuma mão é detectada

- Melhore a iluminação do ambiente.
- Mostre uma das mãos inteiras para a câmera.
- Aproxime ou afaste a mão da câmera.
- Evite fundos muito movimentados.

### Erro ao instalar o MediaPipe

O MediaPipe pode não ser compatível com versões muito recentes do Python. Use Python 3.10, 3.11 ou 3.12 e recrie o ambiente virtual.

```powershell
Remove-Item -Recurse -Force .venv
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### A janela não fecha corretamente

Pressione `Q` enquanto a janela estiver em foco. Se necessário, use o Gerenciador de Tarefas para encerrar o processo.

## Licença

Este projeto não possui uma licença definida. Adicione uma licença antes de permitir uso comercial ou redistribuição por terceiros.
