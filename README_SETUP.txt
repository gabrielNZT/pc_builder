INSTRUÇÕES DE INSTALAÇÃO E EXECUÇÃO

1. Criar ambiente virtual:
python -m venv venv
source venv/bin/activate

2. Instalar dependências:
pip install -r requirements.txt

3. Executar migrações (apenas para criar tabelas do Django, não as tabelas do banco):
python manage.py migrate

4. Criar superusuário:
python manage.py createsuperuser

5. Configurar grupos de permissões:
python setup_permissions.py

6. Executar servidor:
python manage.py runserver

7. Acessar admin:
http://localhost:8000/admin

NOTAS:
- As consultas SQL aparecerão no terminal onde o servidor está rodando
- Para adicionar usuários aos grupos Leitor ou Editor, faça pelo admin em Auth > Usuários
- Leitor: apenas visualização
- Editor: todas as permissões (criar, editar, deletar, visualizar)
