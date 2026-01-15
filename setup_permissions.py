import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pc_builder.settings')
django.setup()

from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from builder.models import (
    Marca, Categoria, Especificacao, Usuario, Telefone,
    Componente, TemValor, Montagem, Inclui, TopicoForum, RespostaForum
)


leitor_group, created = Group.objects.get_or_create(name='Leitor')
editor_group, created = Group.objects.get_or_create(name='Editor')

models = [
    Marca, Categoria, Especificacao, Usuario, Telefone,
    Componente, TemValor, Montagem, Inclui, TopicoForum, RespostaForum
]

for model in models:
    content_type = ContentType.objects.get_for_model(model)
    
    Permission.objects.get_or_create(
        codename=f'view_{model._meta.model_name}',
        content_type=content_type,
        defaults={'name': f'Can view {model._meta.verbose_name}'}
    )
    Permission.objects.get_or_create(
        codename=f'add_{model._meta.model_name}',
        content_type=content_type,
        defaults={'name': f'Can add {model._meta.verbose_name}'}
    )
    Permission.objects.get_or_create(
        codename=f'change_{model._meta.model_name}',
        content_type=content_type,
        defaults={'name': f'Can change {model._meta.verbose_name}'}
    )
    Permission.objects.get_or_create(
        codename=f'delete_{model._meta.model_name}',
        content_type=content_type,
        defaults={'name': f'Can delete {model._meta.verbose_name}'}
    )

leitor_group.permissions.clear()
for model in models:
    content_type = ContentType.objects.get_for_model(model)
    view_permission = Permission.objects.get(content_type=content_type, codename=f'view_{model._meta.model_name}')
    leitor_group.permissions.add(view_permission)

editor_group.permissions.clear()
for model in models:
    content_type = ContentType.objects.get_for_model(model)
    permissions = Permission.objects.filter(content_type=content_type)
    editor_group.permissions.add(*permissions)

print("Grupos 'Leitor' e 'Editor' configurados com sucesso!")
print("\nLeitor: apenas visualização")
print("Editor: visualização, criação, edição e exclusão")
