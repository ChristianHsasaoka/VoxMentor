## Como executar o projeto

O VoxMentor é uma aplicação web desenvolvida com Next.js e TypeScript no frontend, FastAPI e Python no backend, além de utilizar MySQL como banco de dados.

Por isso, diferente de um projeto apenas com HTML, CSS e JavaScript, é necessário instalar algumas dependências e iniciar tanto o frontend quanto o backend para que o projeto funcione corretamente.

### Pré-requisitos

Para executar o projeto, você precisa ter instalado:

* Node.js
* Python
* Git
* XAMPP
* Visual Studio Code ou outro editor de código

Também é necessário utilizar dois terminais ao mesmo tempo: um para o backend e outro para o frontend.

### 1. Clonar o repositório

1. Clique no botão verde escrito "<> Code"
2. Copie o link do repositório
3. Escreva "Terminal" na barra de tarefas do computador
4. No terminal, escreva:

```bash
git clone LINK-DO-REPOSITORIO
```

5. Vá até a pasta onde o projeto foi baixado
6. Abra a pasta do projeto no Visual Studio Code

### 2. Ativar o banco de dados

1. Abra o XAMPP
2. Inicie o Apache
3. Inicie o MySQL
4. Deixe os dois serviços ligados enquanto estiver utilizando o projeto

### 3. Ativar o backend

1. Abra um terminal
2. Entre na pasta do backend:

```bash
cd backend
```
3.
```bash
python -m venv venv
```
4. Ative o ambiente virtual:

```bash
venv\Scripts\activate
```

5. Instale as dependências do projeto:

```bash
pip install -r requirements.txt
```

6. Depois, rode:

```bash
uvicorn app.main:app --reload
```

7. Caso o comando "uvicorn" não seja reconhecido, rode:

```bash
python -m uvicorn app.main:app --reload
```

8. O Backend precisa estar ligado para o projeto funcionar!

### 4. Ativar o frontend

1. Abra outro terminal
2. Entre na pasta do frontend:

```bash
cd frontend
```

3. Caso seja a primeira vez executando o projeto, instale as dependências:

```bash
npm install
```

4. Depois, rode:

```bash
npm run dev
```

5. Se tudo estiver funcionando corretamente, o frontend estará disponível em:

```text
http://localhost:3000
```

6. Abra esse endereço no navegador e seja feliz testando o VoxMentor :)

### AVISOS

O VoxMentor ainda está em desenvolvimento e pode apresentar alguns bugs ou funcionalidades incompletas.

Atualmente, o projeto utiliza um frontend em Next.js, um backend em FastAPI e um banco de dados MySQL, então é necessário manter o MySQL, o backend e o frontend ativos ao mesmo tempo para que o sistema funcione corretamente.

Algumas funcionalidades envolvendo Inteligência Artificial, voz, memória e análise de arquivos ainda estão sendo desenvolvidas e podem sofrer alterações ao longo do projeto.

Caso encontre algum bug ou tenha alguma sugestão, ficarei feliz se me mandar uma mensagem pelo GitHub ou LinkedIn <3
