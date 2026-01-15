CREATE OR REPLACE VIEW vista_custo_total_usuario AS
SELECT
    u.id_usuario,
    u.nome,
    COALESCE(SUM(c.preco_estimado * i.quantidade), 0) AS valor_total
FROM
    USUARIO u
    LEFT JOIN MONTAGEM m ON u.id_usuario = m.id_usuario
    LEFT JOIN INCLUI i ON m.id_montagem = i.id_montagem
    LEFT JOIN COMPONENTE c ON i.id_componente = c.id_componente
GROUP BY
    u.id_usuario, u.nome
ORDER BY
    valor_total DESC;

CREATE OR REPLACE VIEW vista_componentes_multiplas_montagens AS
SELECT
    c.id_componente,
    c.nome_modelo,
    c.preco_estimado,
    COUNT(DISTINCT i.id_montagem) AS qtd_montagens,
    SUM(i.quantidade) AS total_unidades
FROM
    COMPONENTE c
    JOIN INCLUI i ON c.id_componente = i.id_componente
GROUP BY
    c.id_componente, c.nome_modelo, c.preco_estimado
HAVING
    COUNT(DISTINCT i.id_montagem) >= 2
ORDER BY
    qtd_montagens DESC, total_unidades DESC;

CREATE OR REPLACE VIEW vista_media_respostas_topico AS
SELECT
    t.id_topico,
    t.titulo,
    u.nome AS autor,
    t.data_criacao,
    COUNT(r.id_resposta) AS total_respostas,
    (
        SELECT AVG(resp_count)
        FROM (
            SELECT COUNT(*) AS resp_count
            FROM RESPOSTA_FORUM
            GROUP BY id_topico
        ) AS sub_media
    ) AS media_geral_respostas
FROM
    TOPICO_FORUM t
    JOIN USUARIO u ON t.id_usuario = u.id_usuario
    LEFT JOIN RESPOSTA_FORUM r ON t.id_topico = r.id_topico
GROUP BY
    t.id_topico, t.titulo, u.nome, t.data_criacao
ORDER BY
    total_respostas DESC;

CREATE OR REPLACE VIEW vista_componentes_acima_media AS
SELECT
    c.id_componente,
    c.nome_modelo,
    c.preco_estimado,
    (
        SELECT AVG(c2.preco_estimado)
        FROM COMPONENTE c2
        JOIN MARCA m2 ON c2.id_marca = m2.id_marca
        WHERE m2.nome_marca IN ('Kingston', 'Corsair')
    ) AS media_marcas_especificas
FROM
    COMPONENTE c
    JOIN MARCA m ON c.id_marca = m.id_marca
WHERE
    m.nome_marca IN ('Kingston', 'Corsair')
    AND c.preco_estimado > (
        SELECT AVG(c2.preco_estimado)
        FROM COMPONENTE c2
        JOIN MARCA m2 ON c2.id_marca = m2.id_marca
        WHERE m2.nome_marca IN ('Kingston', 'Corsair')
    )
ORDER BY
    c.preco_estimado DESC;

CREATE OR REPLACE VIEW vista_usuarios_ativos_forum AS
SELECT
    u.id_usuario,
    u.nome,
    u.email,
    COUNT(DISTINCT r.id_resposta) AS total_respostas
FROM
    USUARIO u
    JOIN RESPOSTA_FORUM r ON u.id_usuario = r.id_usuario
GROUP BY
    u.id_usuario, u.nome, u.email
HAVING
    COUNT(DISTINCT r.id_resposta) > 0
ORDER BY
    total_respostas DESC;
