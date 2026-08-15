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

1. Clique no botão verde escrito `<> Code`
2. Copie o link do repositório
3. Escreva `Terminal` na barra de tarefas do computador
4. No terminal, escreva:

```bash
git clone LINK-DO-REPOSITORIO
```

5. Vá até a pasta onde o projeto foi baixado
6. Abra a pasta do projeto no Visual Studio Code

### 2. Ativar o banco de dados

1. Abra o XAMPP
2. Inicie o MySQL
3. Caso queira utilizar o phpMyAdmin, inicie também o Apache
4. Deixe o MySQL ligado enquanto estiver utilizando o projeto

Depois, crie o banco de dados chamado `voxmentor`.

Você pode fazer isso pelo phpMyAdmin ou executando:

```sql
CREATE DATABASE voxmentor
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

As tabelas utilizadas pelo projeto serão criadas automaticamente pelo backend quando ele for iniciado.

### 3. Configurar as variáveis de ambiente

Dentro da pasta `backend`, crie um arquivo chamado:

```text
.env
```

Dentro dele, coloque:

```env
DATABASE_URL=mysql+pymysql://root:SUA_SENHA@localhost:3306/voxmentor
OPENAI_API_KEY=SUA_CHAVE_DA_OPENAI
```

Substitua:

```text
SUA_SENHA
```

pela senha do seu usuário `root` do MySQL.

E substitua:

```text
SUA_CHAVE_DA_OPENAI
```

pela sua própria API Key da OpenAI.

Importante: a API Key da OpenAI é necessária para utilizar as funcionalidades de Inteligência Artificial e voz do VoxMentor.

Nunca compartilhe sua chave da OpenAI publicamente.

### 4. Ativar o backend

1. Abra um terminal
2. Entre na pasta do backend:

```bash
cd backend
```

3. Crie o ambiente virtual:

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

7. Caso o comando `uvicorn` não seja reconhecido, rode:

```bash
python -m uvicorn app.main:app --reload
```

8. Se tudo estiver funcionando corretamente, o backend estará disponível em:

```text
http://localhost:8000
```

O backend precisa estar ligado para o projeto funcionar.

### 5. Ativar o frontend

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

Para utilizar as funcionalidades de Inteligência Artificial e conversa por voz, também é necessário possuir uma API Key válida da OpenAI com créditos disponíveis.

Algumas funcionalidades envolvendo Inteligência Artificial, voz, memória e análise de arquivos ainda estão sendo desenvolvidas e podem sofrer alterações ao longo do projeto.

Caso encontre algum bug ou tenha alguma sugestão, ficarei feliz se me mandar uma mensagem pelo GitHub ou LinkedIn <3
