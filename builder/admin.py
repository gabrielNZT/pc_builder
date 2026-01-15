from django.contrib import admin
from django.contrib.auth.models import Group, Permission
from django.contrib import messages
from django.db import IntegrityError, InternalError, transaction, connection
from django.shortcuts import render, redirect
from django.urls import path
from .models import (
    Marca, Categoria, Especificacao, Usuario, Telefone,
    Componente, TemValor, Montagem, Inclui, TopicoForum, RespostaForum,
    VistaCustoTotalUsuario, VistaComponentesMultiplasMontagens,
    VistaMediaRespostasTopico, VistaComponentesAcimaMedia,
    VistaUsuariosAtivosForum, VistaResumoMontagens
)
from .forms import ComponenteAdminForm, AjustarPrecoMarcaForm


class TelefoneInline(admin.TabularInline):
    model = Telefone
    extra = 1
    fields = ('valor',)


class TemValorInline(admin.TabularInline):
    model = TemValor
    extra = 1
    autocomplete_fields = ['id_especificacao']


class IncluiInline(admin.TabularInline):
    model = Inclui
    extra = 1
    fields = ('id_componente', 'quantidade', 'preco_unitario', 'subtotal')
    readonly_fields = ('preco_unitario', 'subtotal')
    raw_id_fields = ('id_componente',)
    
    def preco_unitario(self, obj):
        if obj.id_componente and obj.id_componente.preco_estimado:
            return f"R$ {obj.id_componente.preco_estimado:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
        return "R$ 0,00"
    preco_unitario.short_description = 'Preço Unitário'
    
    def subtotal(self, obj):
        if obj.id_componente and obj.id_componente.preco_estimado and obj.quantidade:
            valor = obj.id_componente.preco_estimado * obj.quantidade
            return f"R$ {valor:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
        return "R$ 0,00"
    subtotal.short_description = 'Subtotal'
    
    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        formset.form.base_fields['id_componente'].widget.can_add_related = False
        formset.form.base_fields['id_componente'].widget.can_change_related = False
        formset.form.base_fields['id_componente'].widget.can_delete_related = False
        return formset


class RespostaForumInline(admin.TabularInline):
    model = RespostaForum
    extra = 1
    fields = ('texto_resposta', 'id_usuario', 'data_resposta')
    readonly_fields = ('data_resposta',)


@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ('id_marca', 'nome_marca')
    search_fields = ('nome_marca',)
    ordering = ('nome_marca',)
    actions = ['ajustar_preco_marca_action']
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:marca_id>/ajustar-preco/', self.admin_site.admin_view(self.ajustar_preco_view), name='marca_ajustar_preco'),
        ]
        return custom_urls + urls
    
    def ajustar_preco_view(self, request, marca_id):
        marca = Marca.objects.get(pk=marca_id)
        
        if request.method == 'POST':
            form = AjustarPrecoMarcaForm(request.POST)
            if form.is_valid():
                percentual = form.cleaned_data['percentual']
                try:
                    with connection.cursor() as cursor:
                        cursor.execute("CALL ajustar_preco_por_marca(%s, %s)", [marca_id, percentual])
                    messages.success(request, f'Preços da marca {marca.nome_marca} ajustados em {percentual}%')
                    return redirect('admin:builder_marca_changelist')
                except Exception as e:
                    messages.error(request, f'Erro ao ajustar preços: {str(e)}')
        else:
            form = AjustarPrecoMarcaForm()
        
        context = {
            'form': form,
            'marca': marca,
            'title': f'Ajustar Preços - {marca.nome_marca}',
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
        }
        return render(request, 'admin/builder/marca/ajustar_preco.html', context)
    
    def ajustar_preco_marca_action(self, request, queryset):
        if queryset.count() == 1:
            marca = queryset.first()
            return redirect('admin:marca_ajustar_preco', marca_id=marca.id_marca)
        else:
            messages.warning(request, 'Selecione apenas uma marca por vez para ajustar preços.')
    
    ajustar_preco_marca_action.short_description = 'Ajustar preços da marca selecionada'


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id_categoria', 'nome_categoria')
    search_fields = ('nome_categoria',)
    ordering = ('nome_categoria',)


@admin.register(Especificacao)
class EspecificacaoAdmin(admin.ModelAdmin):
    list_display = ('id_especificacao', 'nome_especificacao')
    search_fields = ('nome_especificacao',)
    ordering = ('nome_especificacao',)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('id_usuario', 'nome', 'email', 'cidade', 'estado')
    search_fields = ('nome', 'email', 'cidade')
    list_filter = ('estado', 'cidade')
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome', 'email')
        }),
        ('Endereço', {
            'fields': ('logradouro', 'numero', 'rua', 'bairro', 'cidade', 'estado', 'cep')
        }),
    )
    inlines = [TelefoneInline]


@admin.register(Telefone)
class TelefoneAdmin(admin.ModelAdmin):
    list_display = ('id_telefone', 'id_usuario', 'valor')
    search_fields = ('valor', 'id_usuario__nome'), 'id_componente'
    autocomplete_fields = ['id_usuario']


@admin.register(Componente)
class ComponenteAdmin(admin.ModelAdmin):
    form = ComponenteAdminForm
    list_display = ('id_componente', 'nome_modelo', 'id_marca', 'preco_estimado')
    search_fields = ('nome_modelo', 'id_marca__nome_marca', 'id_componente')
    list_filter = ('id_marca',)
    autocomplete_fields = ['id_marca']
    inlines = [TemValorInline]



@admin.register(TemValor)
class TemValorAdmin(admin.ModelAdmin):
    list_display = ('id_componente', 'id_especificacao')
    search_fields = ('id_componente__nome_modelo', 'id_especificacao__nome_especificacao')
    autocomplete_fields = ['id_componente', 'id_especificacao']


@admin.register(Montagem)
class MontagemAdmin(admin.ModelAdmin):
    list_display = ('id_montagem', 'nome_montagem', 'id_usuario', 'data_criacao', 'preco_total_montagem')
    search_fields = ('nome_montagem', 'id_usuario__nome')
    list_filter = ('data_criacao',)
    readonly_fields = ('data_criacao', 'preco_total_montagem')
    autocomplete_fields = ['id_usuario']
    inlines = [IncluiInline]
    
    def preco_total_montagem(self, obj):
        if obj.pk:
            total = sum(
                (item.id_componente.preco_estimado or 0) * item.quantidade
                for item in obj.inclui_set.all()
                if item.id_componente
            )
            return f"R$ {total:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
        return "R$ 0,00"
    preco_total_montagem.short_description = 'Preço Total'
    
    fieldsets = (
        ('Informações da Montagem', {
            'fields': ('nome_montagem', 'id_usuario', 'data_criacao')
        }),
        ('Resumo Financeiro', {
            'fields': ('preco_total_montagem',),
            'classes': ('wide',)
        }),
    )


@admin.register(Inclui)
class IncluiAdmin(admin.ModelAdmin):
    list_display = ('id_montagem', 'id_componente', 'quantidade')
    search_fields = ('id_montagem__nome_montagem', 'id_componente__nome_modelo')
    autocomplete_fields = ['id_montagem', 'id_componente']


@admin.register(TopicoForum)
class TopicoForumAdmin(admin.ModelAdmin):
    list_display = ('id_topico', 'titulo', 'id_usuario', 'data_criacao')
    search_fields = ('titulo', 'id_usuario__nome')
    list_filter = ('data_criacao',)
    readonly_fields = ('data_criacao',)
    autocomplete_fields = ['id_usuario']
    inlines = [RespostaForumInline]


@admin.register(RespostaForum)
class RespostaForumAdmin(admin.ModelAdmin):
    list_display = ('id_resposta', 'id_topico', 'id_usuario', 'data_resposta')
    search_fields = ('texto_resposta', 'id_usuario__nome', 'id_topico__titulo')
    list_filter = ('data_resposta',)
    readonly_fields = ('data_resposta',)
    autocomplete_fields = ['id_usuario', 'id_topico']


@admin.register(VistaCustoTotalUsuario)
class VistaCustoTotalUsuarioAdmin(admin.ModelAdmin):
    list_display = ('id_usuario', 'nome', 'valor_total_formatado')
    search_fields = ('nome',)
    ordering = ('-valor_total',)
    
    def valor_total_formatado(self, obj):
        return f"R$ {obj.valor_total:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
    valor_total_formatado.short_description = 'Valor Total'
    valor_total_formatado.admin_order_field = 'valor_total'
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VistaComponentesMultiplasMontagens)
class VistaComponentesMultiplasMontagensAdmin(admin.ModelAdmin):
    list_display = ('id_componente', 'nome_modelo', 'preco_formatado', 'qtd_montagens', 'total_unidades')
    search_fields = ('nome_modelo',)
    ordering = ('-qtd_montagens', '-total_unidades')
    
    def preco_formatado(self, obj):
        return f"R$ {obj.preco_estimado:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
    preco_formatado.short_description = 'Preço Estimado'
    preco_formatado.admin_order_field = 'preco_estimado'
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VistaMediaRespostasTopico)
class VistaMediaRespostasTopicoAdmin(admin.ModelAdmin):
    list_display = ('id_topico', 'titulo', 'autor', 'data_criacao', 'total_respostas', 'media_geral_formatada')
    search_fields = ('titulo', 'autor')
    list_filter = ('data_criacao',)
    ordering = ('-total_respostas',)
    
    def media_geral_formatada(self, obj):
        if obj.media_geral_respostas:
            return f"{obj.media_geral_respostas:.2f}"
        return "0.00"
    media_geral_formatada.short_description = 'Média Geral de Respostas'
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VistaComponentesAcimaMedia)
class VistaComponentesAcimaMediaAdmin(admin.ModelAdmin):
    list_display = ('id_componente', 'nome_modelo', 'preco_formatado', 'media_formatada')
    search_fields = ('nome_modelo',)
    ordering = ('-preco_estimado',)
    
    def preco_formatado(self, obj):
        return f"R$ {obj.preco_estimado:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
    preco_formatado.short_description = 'Preço Estimado'
    preco_formatado.admin_order_field = 'preco_estimado'
    
    def media_formatada(self, obj):
        if obj.media_marcas_especificas:
            return f"R$ {obj.media_marcas_especificas:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')
        return "R$ 0,00"
    media_formatada.short_description = 'Média Kingston/Corsair'
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VistaUsuariosAtivosForum)
class VistaUsuariosAtivosForumAdmin(admin.ModelAdmin):
    list_display = ('id_usuario', 'nome', 'email', 'total_respostas')
    search_fields = ('nome', 'email')
    ordering = ('-total_respostas',)
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(VistaResumoMontagens)
class VistaResumoMontagensAdmin(admin.ModelAdmin):
    list_display = ('id_montagem', 'proprietario', 'data_criacao', 'qtd_componentes_distintos', 'total_pecas_vinculadas')
    search_fields = ('proprietario',)
    list_filter = ('data_criacao',)
    ordering = ('-data_criacao',)
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


admin.site.site_header = 'PC Builder - Administração'
admin.site.site_title = 'PC Builder Admin'
admin.site.index_title = 'Gerenciamento do Sistema'
