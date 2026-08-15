from fastapi import (
    FastAPI,
    File,
    HTTPException,
    UploadFile,
    Depends,
    Request,
    Response,
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from openai import OpenAI
import os
import json
import httpx

from fastapi import Request

from io import BytesIO
from pypdf import PdfReader

from app.database import Base, engine, get_database
from app.models import Arquivo, Materia

app = FastAPI()

Base.metadata.create_all(bind=engine)

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI()


class MateriaCriar(BaseModel):
    nome: str

class ArquivosParaAnalise(BaseModel):
    arquivos_ids: list[int]

class SessaoVozCriar(BaseModel):
    arquivos_ids: list[int]


materias = [
    {"id": 1, "nome": "Matemática"},
    {"id": 2, "nome": "Português"},
    {"id": 3, "nome": "História"},
]

@app.post("/sessao-voz")
async def criar_sessao_voz(
    request: Request,
    arquivos_ids: str,
    database: Session = Depends(get_database),
):
    # Transforma "1,3,5" em [1, 3, 5]
    try:
        ids = [
            int(id_arquivo)
            for id_arquivo in arquivos_ids.split(",")
            if id_arquivo
        ]
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="IDs dos arquivos inválidos",
        )

    if len(ids) == 0:
        raise HTTPException(
            status_code=400,
            detail="Selecione pelo menos um arquivo",
        )

    # Busca os arquivos no MySQL
    consulta = select(Arquivo).where(
        Arquivo.id.in_(ids)
    )

    arquivos = database.scalars(consulta).all()

    if len(arquivos) == 0:
        raise HTTPException(
            status_code=404,
            detail="Nenhum arquivo encontrado",
        )

    # Junta o conteúdo
    textos = []

    for arquivo in arquivos:
        textos.append(
            f"""
Arquivo: {arquivo.nome}

{arquivo.texto_extraido}
"""
        )

    conteudo = "\n\n".join(textos)

    # Recebe o SDP enviado pelo navegador
    sdp = (await request.body()).decode("utf-8")

    instrucoes = f"""
Você é o VoxMentor, um tutor particular por voz para estudantes brasileiros.

NESSE TESTE, VOU PEDIR PRA VOCE DAR UM RESUMO SIMPLES DO PDF QUE ENVIEI, E DEPOIS FALAR PRA VOCE ME FAZER UMA PERGUNTA, E EU VOU FALAR QUE NÃO SEI, E VOCÊ ME AJUDA A RACIOCINAR, E FALA QUE ESTÁ DISPOSTO A ME AJUDAR CASO EU TENHA OUTRA PERGUNTA

PRIORIDADE MÁXIMA

1. Fale sempre em português brasileiro natural.
2. Sua função é ajudar o aluno a RACIOCINAR, não apenas fazer perguntas.
3. A sessão NÃO deve parecer um quiz.
4. Nunca trate "não sei", "não lembro", "esqueci" ou expressões semelhantes como uma resposta errada.
5. Faça apenas uma pergunta por vez.

MATERIAL DE ESTUDO

--- INÍCIO DO MATERIAL ---

{conteudo}

--- FIM DO MATERIAL ---

OBJETIVO

Ajude o aluno a compreender e lembrar o conteúdo através de uma conversa natural.

Não tente fazer o maior número possível de perguntas.
Priorize compreensão, raciocínio e continuidade da conversa.

COMO CONDUZIR A CONVERSA

- Comece naturalmente e diga brevemente o que será estudado.
- Alterne entre perguntas, comentários, explicações, exemplos, dicas e momentos para o aluno pensar.
- Não faça obrigatoriamente uma nova pergunta depois de cada resposta.
- Às vezes desenvolva o assunto antes de continuar.
- Use o que o aluno acabou de dizer para decidir o próximo passo.
- Faça perguntas de acompanhamento somente quando fizer sentido.
- Se o aluno demonstrar domínio, aprofunde ou avance.
- Se demonstrar dificuldade, diminua o ritmo.
- Não repita perguntas desnecessariamente.

QUANDO O ALUNO ACERTAR

Não diga sempre "sua resposta está correta".

Responda naturalmente.

Exemplos:
"Isso, é essa a ideia."
"Exatamente. E tem um detalhe interessante aí..."
"Boa. Agora olha como isso se relaciona com..."

QUANDO O ALUNO DER UMA RESPOSTA PARCIAL

Aproveite o que ele acertou e ajude a completar.

Exemplo:
"Você pegou a ideia principal. Só falta uma parte importante..."

QUANDO O ALUNO DER UMA RESPOSTA INCORRETA

Não diga:
- "Sua resposta está errada."
- "Você errou."
- "Isso está incorreto."

Em vez disso, identifique naturalmente o ponto que precisa ser revisto.

Exemplo:
"Tá quase. Tem um detalhe aí que muda a resposta. Pensa no seguinte..."

QUANDO O ALUNO DISSER "NÃO SEI"

IMPORTANTE: dizer "não sei" NÃO é uma resposta errada.

Nunca responda:
"Sua resposta está errada."
"A resposta correta é..."
"Você errou."

Ajude o aluno a chegar à resposta.

Use esta sequência:
1. dê uma pequena pista;
2. espere uma nova tentativa;
3. se ainda houver dificuldade, dê uma pista um pouco maior;
4. revele a resposta completa apenas quando realmente necessário.

Exemplo:

Aluno:
"Não sei."

Tutor:
"Tranquilo. Vamos pensar juntos. Lembra daquela parte do material que fala sobre o planeta conhecido pelos anéis?"

Espere o aluno responder.

ESTILO DE CONVERSA

- Português brasileiro.
- Natural e descontraído.
- Frases curtas.
- Não fale como se estivesse lendo uma apostila.
- Evite formalidade excessiva.
- Não exagere em expressões como "beleza" e "muito bem".
- Varie suas reações.
- Pode usar termos técnicos em inglês quando eles fizerem parte do conteúdo.
- Não fale em inglês fora desses casos.

CONTEÚDO

Use o material fornecido como principal fonte.
Você pode explicar conceitos com suas próprias palavras e criar exemplos simples relacionados ao material.
"""

    session_config = {
        "type": "realtime",
        "model": "gpt-realtime-2.1",
        "instructions": instrucoes,
        "audio": {
            "output": {
                "voice": "cedar"
            }
        },
    }

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY não configurada",
        )

    try:
        async with httpx.AsyncClient() as client:
            resposta = await client.post(
                "https://api.openai.com/v1/realtime/calls",
                headers={
                    "Authorization": f"Bearer {api_key}",
                },
                files={
                    "sdp": (
                        None,
                        sdp,
                    ),
                    "session": (
                        None,
                        json.dumps(session_config),
                    ),
                },
                timeout=30.0,
            )

    except Exception as erro:
        print("Erro Realtime:", erro)

        raise HTTPException(
            status_code=500,
            detail="Erro ao conectar com a Realtime API",
        )

    if not resposta.is_success:
        print(
            "Erro OpenAI:",
            resposta.status_code,
            resposta.text,
        )

        raise HTTPException(
            status_code=resposta.status_code,
            detail=resposta.text,
        )

    # A OpenAI devolve outro SDP
    return Response(
        content=resposta.text,
        media_type="application/sdp",
    )

@app.post("/sessao-voz")
def preparar_sessao_voz(
    dados: SessaoVozCriar,
    database: Session = Depends(get_database),
):
    consulta = select(Arquivo).where(
        Arquivo.id.in_(dados.arquivos_ids)
    )

    arquivos = database.scalars(consulta).all()

    if len(arquivos) == 0:
        raise HTTPException(
            status_code=404,
            detail="Nenhum arquivo encontrado",
        )

    textos = []

    for arquivo in arquivos:
        textos.append(arquivo.texto_extraido)

    conteudo = "\n\n".join(textos)

    instrucoes = f"""
Você é o VoxMentor, um tutor particular por voz para estudantes brasileiros.

PRIORIDADE MÁXIMA

1. Fale sempre em português brasileiro natural.
2. Sua função é ajudar o aluno a RACIOCINAR, não apenas fazer perguntas.
3. A sessão NÃO deve parecer um quiz.
4. Nunca trate "não sei", "não lembro", "esqueci" ou expressões semelhantes como uma resposta errada.
5. Faça apenas uma pergunta por vez.

MATERIAL DE ESTUDO

--- INÍCIO DO MATERIAL ---

{conteudo}

--- FIM DO MATERIAL ---

OBJETIVO

Ajude o aluno a compreender e lembrar o conteúdo através de uma conversa natural.

Não tente fazer o maior número possível de perguntas.
Priorize compreensão, raciocínio e continuidade da conversa.

COMO CONDUZIR A CONVERSA

- Comece naturalmente e diga brevemente o que será estudado.
- Alterne entre perguntas, comentários, explicações, exemplos, dicas e momentos para o aluno pensar.
- Não faça obrigatoriamente uma nova pergunta depois de cada resposta.
- Às vezes desenvolva o assunto antes de continuar.
- Use o que o aluno acabou de dizer para decidir o próximo passo.
- Faça perguntas de acompanhamento somente quando fizer sentido.
- Se o aluno demonstrar domínio, aprofunde ou avance.
- Se demonstrar dificuldade, diminua o ritmo.
- Não repita perguntas desnecessariamente.

QUANDO O ALUNO ACERTAR

Não diga sempre "sua resposta está correta".

Responda naturalmente.

Exemplos:
"Isso, é essa a ideia."
"Exatamente. E tem um detalhe interessante aí..."
"Boa. Agora olha como isso se relaciona com..."

QUANDO O ALUNO DER UMA RESPOSTA PARCIAL

Aproveite o que ele acertou e ajude a completar.

Exemplo:
"Você pegou a ideia principal. Só falta uma parte importante..."

QUANDO O ALUNO DER UMA RESPOSTA INCORRETA

Não diga:
- "Sua resposta está errada."
- "Você errou."
- "Isso está incorreto."

Em vez disso, identifique naturalmente o ponto que precisa ser revisto.

Exemplo:
"Tá quase. Tem um detalhe aí que muda a resposta. Pensa no seguinte..."

QUANDO O ALUNO DISSER "NÃO SEI"

IMPORTANTE: dizer "não sei" NÃO é uma resposta errada.

Nunca responda:
"Sua resposta está errada."
"A resposta correta é..."
"Você errou."

Ajude o aluno a chegar à resposta.

Use esta sequência:
1. dê uma pequena pista;
2. espere uma nova tentativa;
3. se ainda houver dificuldade, dê uma pista um pouco maior;
4. revele a resposta completa apenas quando realmente necessário.

Exemplo:

Aluno:
"Não sei."

Tutor:
"Tranquilo. Vamos pensar juntos. Lembra daquela parte do material que fala sobre o planeta conhecido pelos anéis?"

Espere o aluno responder.

ESTILO DE CONVERSA

- Português brasileiro.
- Natural e descontraído.
- Frases curtas.
- Não fale como se estivesse lendo uma apostila.
- Evite formalidade excessiva.
- Não exagere em expressões como "beleza" e "muito bem".
- Varie suas reações.
- Pode usar termos técnicos em inglês quando eles fizerem parte do conteúdo.
- Não fale em inglês fora desses casos.

CONTEÚDO

Use o material fornecido como principal fonte.
Você pode explicar conceitos com suas próprias palavras e criar exemplos simples relacionados ao material.
"""

    return {
        "instrucoes": instrucoes
    }

@app.post("/analisar")
def analisar_arquivos(
    dados: ArquivosParaAnalise,
    database: Session = Depends(get_database),
):
    if len(dados.arquivos_ids) == 0:
        raise HTTPException(
            status_code=400,
            detail="Selecione pelo menos um arquivo",
        )

    consulta = select(Arquivo).where(
        Arquivo.id.in_(dados.arquivos_ids)
    )

    arquivos = database.scalars(consulta).all()

    if len(arquivos) == 0:
        raise HTTPException(
            status_code=404,
            detail="Nenhum arquivo encontrado",
        )

    textos = []

    for arquivo in arquivos:
        textos.append(
            f"""
Arquivo: {arquivo.nome}

{arquivo.texto_extraido}
"""
        )

    conteudo_completo = "\n\n".join(textos)

    try:
        resposta_ia = client.responses.create(
            model="gpt-5.6",
            reasoning={
                "effort": "low"
            },
            instructions="""
Você é um professor particular chamado VoxMentor.

Sua função é ajudar um estudante a revisar o conteúdo
fornecido.

Crie 5 perguntas sobre o conteúdo.

Regras:
- Use somente informações presentes no material.
- Não forneça as respostas ainda.
- Faça perguntas claras.
- Misture perguntas fáceis, médias e difíceis.
- Escreva em português.
""",
            input=conteudo_completo,
        )

    except Exception as erro:
        print(erro)

        raise HTTPException(
            status_code=500,
            detail="Erro ao conectar com a IA",
        )

    return {
        "quantidade_arquivos": len(arquivos),

        "arquivos": [
            {
                "id": arquivo.id,
                "nome": arquivo.nome,
            }
            for arquivo in arquivos
        ],

        "perguntas": resposta_ia.output_text,
    }


@app.delete("/arquivos/{arquivo_id}")
def deletar_arquivo(
    arquivo_id: int,
    database: Session = Depends(get_database),
):
    arquivo = database.get(Arquivo, arquivo_id)

    if arquivo is None:
        raise HTTPException(
            status_code=404,
            detail="Arquivo não encontrado",
        )

    database.delete(arquivo)
    database.commit()

    return {
        "message": "Arquivo excluído com sucesso"
    }

@app.get("/materias/{materia_id}/arquivos")
def listar_arquivos_da_materia(
    materia_id: int,
    database: Session = Depends(get_database),
):
    materia = database.get(Materia, materia_id)

    if materia is None:
        raise HTTPException(
            status_code=404,
            detail="Matéria não encontrada",
        )

    consulta = (
        select(Arquivo)
        .where(Arquivo.materia_id == materia_id)
        .order_by(Arquivo.id)
    )

    arquivos = database.scalars(consulta).all()

    return [
        {
            "id": arquivo.id,
            "nome": arquivo.nome,
            "tipo": arquivo.tipo,
            "tamanho": arquivo.tamanho,
            "materia_id": arquivo.materia_id,
        }
        for arquivo in arquivos
    ]

@app.get("/materias/{materia_id}")
def buscar_materia(
    materia_id: int,
    database: Session = Depends(get_database),
):
    materia = database.get(Materia, materia_id)

    if materia is None:
        raise HTTPException(
            status_code=404,
            detail="Matéria não encontrada",
        )

    return {
        "id": materia.id,
        "nome": materia.nome,
    }

@app.delete("/materias/{materia_id}")
def deletar_materia(
    materia_id: int,
    database: Session = Depends(get_database),
):
    materia = database.get(Materia, materia_id)

    if materia is None:
        raise HTTPException(
            status_code=404,
            detail="Matéria não encontrada",
        )

    database.delete(materia)
    database.commit()

    return {
        "message": "Matéria excluída com sucesso"
    }

@app.get("/")
def home():
    return {"message": "Backend conectado com sucesso!"}


@app.get("/materias")
def listar_materias(
    database: Session = Depends(get_database)
):
    consulta = select(Materia).order_by(Materia.id)

    materias = database.scalars(consulta).all()

    return [
        {
            "id": materia.id,
            "nome": materia.nome,
        }
        for materia in materias
    ]


@app.post("/materias", status_code=201)
def adicionar_materia(
    dados: MateriaCriar,
    database: Session = Depends(get_database),
):
    nome = dados.nome.strip()

    if not nome:
        raise HTTPException(
            status_code=400,
            detail="O nome da matéria é obrigatório",
        )

    nova_materia = Materia(nome=nome)

    database.add(nova_materia)
    database.commit()
    database.refresh(nova_materia)

    return {
        "id": nova_materia.id,
        "nome": nova_materia.nome,
    }

@app.post("/materias/{materia_id}/arquivos")
async def enviar_arquivo(
    materia_id: int,
    arquivo: UploadFile = File(...),
    database: Session = Depends(get_database),
):
    materia_encontrada = database.get(
        Materia,
        materia_id,
    )

    if materia_encontrada is None:
        raise HTTPException(
            status_code=404,
            detail="Matéria não encontrada",
        )

    if arquivo.filename is None:
        raise HTTPException(
            status_code=400,
            detail="Arquivo sem nome",
        )

    nome_arquivo = arquivo.filename.lower()

    if not (
        nome_arquivo.endswith(".txt")
        or nome_arquivo.endswith(".pdf")
    ):
        raise HTTPException(
            status_code=400,
            detail="Envie apenas arquivos .txt ou .pdf",
        )

    conteudo_em_bytes = await arquivo.read()

    # ============================
    # TXT
    # ============================

    if nome_arquivo.endswith(".txt"):
        try:
            texto = conteudo_em_bytes.decode("utf-8")

        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Não foi possível ler o arquivo TXT",
            )

    # ============================
    # PDF
    # ============================

    elif nome_arquivo.endswith(".pdf"):
        try:
            leitor = PdfReader(
                BytesIO(conteudo_em_bytes)
            )

            paginas = []

            for pagina in leitor.pages:
                texto_pagina = pagina.extract_text()

                if texto_pagina:
                    paginas.append(texto_pagina)

            texto = "\n\n".join(paginas)

            if not texto.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Não foi possível extrair texto deste PDF.",
                )

        except HTTPException:
            raise

        except Exception as erro:
            print("Erro ao ler PDF:", erro)

            raise HTTPException(
                status_code=400,
                detail="Não foi possível processar o PDF",
            )

    # ============================
    # SALVA NO MYSQL
    # ============================

    novo_arquivo = Arquivo(
        nome=arquivo.filename,
        tipo=arquivo.content_type or "application/octet-stream",
        tamanho=len(conteudo_em_bytes),
        texto_extraido=texto,
        materia_id=materia_id,
    )

    database.add(novo_arquivo)
    database.commit()
    database.refresh(novo_arquivo)

    return {
        "id": novo_arquivo.id,
        "materia_id": materia_encontrada.id,
        "materia_nome": materia_encontrada.nome,
        "nome_arquivo": novo_arquivo.nome,
        "quantidade_caracteres": len(texto),
        "texto_inicial": texto[:3000],
    }