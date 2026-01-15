from django.db import models


class Marca(models.Model):
    id_marca = models.AutoField(primary_key=True)
    nome_marca = models.CharField(max_length=255)

    class Meta:
        db_table = 'marca'
        verbose_name = 'Marca'
        verbose_name_plural = 'Marcas'
        managed = False

    def __str__(self):
        return self.nome_marca


class Categoria(models.Model):
    id_categoria = models.AutoField(primary_key=True)
    nome_categoria = models.CharField(max_length=255)

    class Meta:
        db_table = 'categoria'
        verbose_name = 'Categoria'
        verbose_name_plural = 'Categorias'
        managed = False

    def __str__(self):
        return self.nome_categoria


class Especificacao(models.Model):
    id_especificacao = models.AutoField(primary_key=True)
    nome_especificacao = models.CharField(max_length=255)

    class Meta:
        db_table = 'especificacao'
        verbose_name = 'Especificação'
        verbose_name_plural = 'Especificações'
        managed = False

    def __str__(self):
        return self.nome_especificacao


class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    email = models.CharField(max_length=255)
    nome = models.CharField(max_length=255)
    logradouro = models.CharField(max_length=255, blank=True, null=True)
    numero = models.CharField(max_length=20, blank=True, null=True)
    bairro = models.CharField(max_length=100, blank=True, null=True)
    cidade = models.CharField(max_length=100, blank=True, null=True)
    estado = models.CharField(max_length=50, blank=True, null=True)
    cep = models.CharField(max_length=20, blank=True, null=True)
    rua = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'usuario'
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'
        managed = False

    def __str__(self):
        return f"{self.nome} ({self.email})"


class Telefone(models.Model):
    id_telefone = models.AutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario')
    valor = models.CharField(max_length=20)

    class Meta:
        db_table = 'telefone'
        verbose_name = 'Telefone'
        verbose_name_plural = 'Telefones'
        managed = False

    def __str__(self):
        return f"{self.valor} - {self.id_usuario.nome}"


class Componente(models.Model):
    id_componente = models.AutoField(primary_key=True)
    nome_modelo = models.CharField(max_length=255)
    preco_estimado = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    id_marca = models.ForeignKey(Marca, on_delete=models.CASCADE, db_column='id_marca')

    class Meta:
        db_table = 'componente'
        verbose_name = 'Componente'
        verbose_name_plural = 'Componentes'
        managed = False

    def __str__(self):
        return f"{self.nome_modelo} - {self.id_marca.nome_marca}"


class TemValor(models.Model):
    id = models.AutoField(primary_key=True)
    id_componente = models.ForeignKey(Componente, on_delete=models.CASCADE, db_column='id_componente')
    id_especificacao = models.ForeignKey(Especificacao, on_delete=models.CASCADE, db_column='id_especificacao')

    class Meta:
        db_table = 'tem_valor'
        verbose_name = 'Especificação do Componente'
        verbose_name_plural = 'Especificações dos Componentes'
        unique_together = (('id_componente', 'id_especificacao'),)
        managed = False

    def __str__(self):
        return f"{self.id_componente.nome_modelo} - {self.id_especificacao.nome_especificacao}"


class Montagem(models.Model):
    id_montagem = models.AutoField(primary_key=True)
    nome_montagem = models.CharField(max_length=255)
    data_criacao = models.DateTimeField(auto_now_add=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario')

    class Meta:
        db_table = 'montagem'
        verbose_name = 'Montagem'
        verbose_name_plural = 'Montagens'
        managed = False

    def __str__(self):
        return f"{self.nome_montagem} - {self.id_usuario.nome}"


class Inclui(models.Model):
    id = models.AutoField(primary_key=True)
    id_montagem = models.ForeignKey(Montagem, on_delete=models.CASCADE, db_column='id_montagem')
    id_componente = models.ForeignKey(Componente, on_delete=models.CASCADE, db_column='id_componente')
    quantidade = models.IntegerField(default=1)

    class Meta:
        db_table = 'inclui'
        verbose_name = 'Componente da Montagem'
        verbose_name_plural = 'Componentes das Montagens'
        unique_together = (('id_montagem', 'id_componente'),)
        managed = False

    def __str__(self):
        return f"{self.id_montagem.nome_montagem} - {self.id_componente.nome_modelo} (x{self.quantidade})"


class TopicoForum(models.Model):
    id_topico = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=255)
    data_criacao = models.DateTimeField(auto_now_add=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario')

    class Meta:
        db_table = 'topico_forum'
        verbose_name = 'Tópico do Fórum'
        verbose_name_plural = 'Tópicos do Fórum'
        managed = False

    def __str__(self):
        return self.titulo


class RespostaForum(models.Model):
    id_resposta = models.AutoField(primary_key=True)
    texto_resposta = models.TextField()
    data_resposta = models.DateTimeField(auto_now_add=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario')
    id_topico = models.ForeignKey(TopicoForum, on_delete=models.CASCADE, db_column='id_topico')

    class Meta:
        db_table = 'resposta_forum'
        verbose_name = 'Resposta do Fórum'
        verbose_name_plural = 'Respostas do Fórum'
        managed = False

    def __str__(self):
        return f"Resposta de {self.id_usuario.nome} em {self.id_topico.titulo}"


class VistaCustoTotalUsuario(models.Model):
    id_usuario = models.IntegerField(primary_key=True)
    nome = models.CharField(max_length=255)
    valor_total = models.DecimalField(max_digits=15, decimal_places=2)

    class Meta:
        db_table = 'vista_custo_total_usuario'
        verbose_name = 'Custo Total por Usuário'
        verbose_name_plural = 'Custos Totais por Usuário'
        managed = False

    def __str__(self):
        return f"{self.nome} - R$ {self.valor_total}"


class VistaComponentesMultiplasMontagens(models.Model):
    id_componente = models.IntegerField(primary_key=True)
    nome_modelo = models.CharField(max_length=255)
    preco_estimado = models.DecimalField(max_digits=10, decimal_places=2)
    qtd_montagens = models.IntegerField()
    total_unidades = models.IntegerField()

    class Meta:
        db_table = 'vista_componentes_multiplas_montagens'
        verbose_name = 'Componente em Múltiplas Montagens'
        verbose_name_plural = 'Componentes em Múltiplas Montagens'
        managed = False

    def __str__(self):
        return f"{self.nome_modelo} ({self.qtd_montagens} montagens)"


class VistaMediaRespostasTopico(models.Model):
    id_topico = models.IntegerField(primary_key=True)
    titulo = models.CharField(max_length=255)
    autor = models.CharField(max_length=255)
    data_criacao = models.DateTimeField()
    total_respostas = models.IntegerField()
    media_geral_respostas = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    class Meta:
        db_table = 'vista_media_respostas_topico'
        verbose_name = 'Estatística de Respostas por Tópico'
        verbose_name_plural = 'Estatísticas de Respostas por Tópico'
        managed = False

    def __str__(self):
        return f"{self.titulo} ({self.total_respostas} respostas)"


class VistaComponentesAcimaMedia(models.Model):
    id_componente = models.IntegerField(primary_key=True)
    nome_modelo = models.CharField(max_length=255)
    preco_estimado = models.DecimalField(max_digits=10, decimal_places=2)
    media_marcas_especificas = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    class Meta:
        db_table = 'vista_componentes_acima_media'
        verbose_name = 'Componente Kingston/Corsair Acima da Média'
        verbose_name_plural = 'Componentes Kingston/Corsair Acima da Média'
        managed = False

    def __str__(self):
        return f"{self.nome_modelo} - R$ {self.preco_estimado}"


class VistaUsuariosAtivosForum(models.Model):
    id_usuario = models.IntegerField(primary_key=True)
    nome = models.CharField(max_length=255)
    email = models.CharField(max_length=255)
    total_respostas = models.IntegerField()

    class Meta:
        db_table = 'vista_usuarios_ativos_forum'
        verbose_name = 'Usuário Ativo no Fórum'
        verbose_name_plural = 'Usuários Ativos no Fórum'
        managed = False

    def __str__(self):
        return f"{self.nome} ({self.total_respostas} respostas)"


class VistaResumoMontagens(models.Model):
    id_montagem = models.IntegerField(primary_key=True)
    proprietario = models.CharField(max_length=255)
    data_criacao = models.DateTimeField()
    qtd_componentes_distintos = models.IntegerField()
    total_pecas_vinculadas = models.IntegerField()

    class Meta:
        db_table = 'vista_resumo_montagens'
        verbose_name = 'Resumo de Montagem'
        verbose_name_plural = 'Resumo de Montagens'
        managed = False

    def __str__(self):
        return f"Montagem #{self.id_montagem} - {self.proprietario}"
