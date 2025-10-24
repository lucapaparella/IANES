# Bibliotecas
import os
from dotenv import load_dotenv
from google import genai
import serial
import time


# Configuração Arduino
porta = "COM3"
arduino = serial.Serial(porta,9600,timeout=1)
time.sleep(2)
# Configuração I.A.
MODELO = "gemini-flash-latest"

# pip install gTTS pygame
from gtts import gTTS
import pygame, tempfile

def falar(texto):
    arq = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    arq.close()
    gTTS(texto, lang="pt-br").save(arq.name)
    pygame.mixer.init()
    pygame.mixer.music.load(arq.name)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)
    pygame.mixer.quit()
    os.remove(arq.name)



def titulo():
    print("""
          
██╗░░░░█████╗░░░░███╗░░██╗███████╗░██████╗
██║░░░██╔══██╗░░░████╗░██║██╔════╝██╔════╝
██║░░░███████║░░░██╔██╗██║█████╗░░╚█████╗░
██║░░░██╔══██║░░░██║╚████║██╔══╝░░░╚═══██╗
██║██╗██║░░██║██╗██║░╚███║███████╗██████╔╝
╚═╝╚═╝╚═╝░░╚═╝╚═╝╚═╝░░╚══╝╚══════╝╚═════╝░""")
    print("\n")

def carregar_chave():
    load_dotenv()
    chave = (os.getenv("GOOGLE_APIolá_KEY"))
    return chave

def montar_prompt(sistema, historico, pergunta):
    partes = [sistema]
    for turno in historico:
        if turno["papel"] == "Aluno":
            quem = "Aluno"
        else:
            quem = "I.A.Nes"
        partes.append(f"{quem}: {turno["texto"]}")
    partes.append(f"Aluno: {pergunta}")
    partes.append("I.A.Nes")
    return "\n".join(partes)

def perguntar_modelo(cliente,MODELO,prompt):
    resposta = cliente.models.generate_content(model=MODELO,contents=prompt)
    texto = getattr(resposta,"text","") or ""
    return texto

def main():
    os.system("cls")
    titulo()
    chave = carregar_chave()
    cliente = genai.Client(api_key=chave)
    #criar historico
    historico = []
    print("I.A.Nes => Olá, eu sou a inteligencia artificial da discplina IOT")
    while True:
        pergunta = input("Você => ")
        if not pergunta:
            print("I.A.Nes => Desculpe não entendi...")
            continue
        if pergunta.lower() == "sair":
            print("I.A.Nes => Ciao, até mais...")
            break

        if pergunta.lower() == "ligar led":
            arduino.write('1'.encode())
            while True:
                if arduino.in_waiting>0:
                    resposta = arduino.readline().decode().strip()
                    print(resposta)
                    break
            continue

        if pergunta.lower() == "desligar led":
            arduino.write('0'.encode())
            while True:
                if arduino.in_waiting>0:
                    resposta = arduino.readline().decode().strip()
                    print(resposta)
                    break
            continue

        sistema = "Voçê é um assistente. Responda em portugues do Brasil, claro, direto e no máximo 2-3 frases"
        prompt = montar_prompt(sistema, historico, pergunta)
        resposta = perguntar_modelo(cliente,MODELO,prompt)

        historico.append({"papel":"Aluno","texto":pergunta})
        historico.append({"papel":"I.A.Nes","texto":resposta})

        #Mostrar a Resposta
        print(f"I.A.Nes => {resposta}")
        falar(resposta)

if __name__ == "__main__":
    main()