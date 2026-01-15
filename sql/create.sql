CREATE DATABASE pc_builder WITH ENCODING 'UTF8';

-- Criação de usuários e concessão de privilégios

CREATE USER admin_pc_builder WITH PASSWORD 'admin';
GRANT ALL PRIVILEGES ON DATABASE pc_builder TO admin_pc_builder;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin_pc_builder;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO admin_pc_builder;

CREATE USER leitor_pc_builder WITH PASSWORD 'leitor';
GRANT CONNECT ON DATABASE pc_builder TO leitor_pc_builder;
GRANT USAGE ON SCHEMA public TO leitor_pc_builder;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO leitor_pc_builder;

CREATE TABLE MARCA (
    id_marca SERIAL PRIMARY KEY,
    nome_marca VARCHAR(255) NOT NULL
);

CREATE TABLE CATEGORIA (
    id_categoria SERIAL PRIMARY KEY,
    nome_categoria VARCHAR(255) NOT NULL
);

CREATE TABLE ESPECIFICACAO (
    id_especificacao SERIAL PRIMARY KEY,
    nome_especificacao VARCHAR(255) NOT NULL
);

CREATE TABLE USUARIO (
    id_usuario SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    nome VARCHAR(255) NOT NULL,
    logradouro VARCHAR(255),
    numero VARCHAR(20),
    bairro VARCHAR(100),
    cidade VARCHAR(100),
    estado VARCHAR(50),
    cep VARCHAR(20),
    rua VARCHAR(255) 
);

CREATE TABLE TELEFONE (
    id_telefone SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL,
    valor VARCHAR(20) NOT NULL,
    CONSTRAINT fk_telefone_usuario FOREIGN KEY (id_usuario) REFERENCES USUARIO (id_usuario)
);

  CREATE TABLE COMPONENTE (
      id_componente SERIAL PRIMARY KEY,
      nome_modelo VARCHAR(255) NOT NULL,
      preco_estimado NUMERIC(10, 2),
      id_marca INT NOT NULL,
      CONSTRAINT fk_componente_marca FOREIGN KEY (id_marca) REFERENCES MARCA (id_marca)
  );

CREATE TABLE TEM_VALOR (
    id_componente INT NOT NULL,
    id_especificacao INT NOT NULL,
    PRIMARY KEY (id_componente, id_especificacao),
    CONSTRAINT fk_temvalor_componente FOREIGN KEY (id_componente) REFERENCES COMPONENTE (id_componente),
    CONSTRAINT fk_temvalor_especificacao FOREIGN KEY (id_especificacao) REFERENCES ESPECIFICACAO (id_especificacao)
);

CREATE TABLE MONTAGEM (
    id_montagem SERIAL PRIMARY KEY,
    nome_montagem VARCHAR(255) NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_usuario INT NOT NULL,
    CONSTRAINT fk_montagem_usuario FOREIGN KEY (id_usuario) REFERENCES USUARIO (id_usuario)
);

CREATE TABLE INCLUI (
    id_montagem INT NOT NULL,
    id_componente INT NOT NULL,
    quantidade INT DEFAULT 1,
    PRIMARY KEY (id_montagem, id_componente),
    CONSTRAINT fk_inclui_montagem FOREIGN KEY (id_montagem) REFERENCES MONTAGEM (id_montagem),
    CONSTRAINT fk_inclui_componente FOREIGN KEY (id_componente) REFERENCES COMPONENTE (id_componente)
);

CREATE TABLE TOPICO_FORUM (
    id_topico SERIAL PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_usuario INT NOT NULL,
    CONSTRAINT fk_topico_usuario FOREIGN KEY (id_usuario) REFERENCES USUARIO (id_usuario)
);

CREATE TABLE RESPOSTA_FORUM (
    id_resposta SERIAL PRIMARY KEY,
    texto_resposta TEXT NOT NULL,
    data_resposta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_usuario INT NOT NULL,
    id_topico INT NOT NULL,
    CONSTRAINT fk_resposta_usuario FOREIGN KEY (id_usuario) REFERENCES USUARIO (id_usuario),
    CONSTRAINT fk_resposta_topico FOREIGN KEY (id_topico) REFERENCES TOPICO_FORUM (id_topico)
);

-- Atualiza os preços de todos os itens de uma marca específica.

CREATE OR REPLACE PROCEDURE ajustar_preco_por_marca(p_id_marca INT, p_percentual NUMERIC)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE COMPONENTE
    SET preco_estimado = preco_estimado * (1 + p_percentual / 100)
    WHERE id_marca = p_id_marca;
END;
$$;

-- Impedir que um componente seja inserido ou atualizado com um preço estimado negativo.

CREATE OR REPLACE FUNCTION fn_impedir_preco_negativo()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.preco_estimado < 0 THEN
        RAISE EXCEPTION 'O preco do componente nao pode ser negativo';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_validar_preco_componente
BEFORE INSERT OR UPDATE ON COMPONENTE
FOR EACH ROW
EXECUTE FUNCTION fn_impedir_preco_negativo();


INSERT INTO MARCA (nome_marca) VALUES 
('Intel'), ('AMD'), ('NVIDIA'), ('Asus'), ('Gigabyte'), 
('MSI'), ('Corsair'), ('Kingston'), ('Samsung'), ('EVGA');

INSERT INTO CATEGORIA (nome_categoria) VALUES 
('Processador'), ('Placa de Vídeo'), ('Placa Mãe'), ('Memória RAM'), ('SSD'), 
('Fonte'), ('Gabinete'), ('Cooler'), ('Monitor'), ('Periférico');

INSERT INTO ESPECIFICACAO (nome_especificacao) VALUES 
('Socket'), ('Frequência Base'), ('Quantidade de Núcleos'), ('VRAM'), ('TDP'), 
('Capacidade'), ('Tipo de Memória'), ('Formato'), ('Certificação 80 Plus'), ('Latência CAS');

INSERT INTO USUARIO (email, nome, logradouro, numero, bairro, cidade, estado, cep, rua) VALUES 
('joao.silva@gmail.com', 'João Silva', 'Av. Paulista', '100', 'Bela Vista', 'São Paulo', 'SP', '01310-100', 'Av. Paulista'),
('maria.santos@hotmail.com', 'Maria Santos', 'Rua das Flores', '20', 'Centro', 'Rio de Janeiro', 'RJ', '20000-000', 'Rua das Flores'),
('pedro.souza@yahoo.com', 'Pedro Souza', 'Rua da Bahia', '305', 'Lourdes', 'Belo Horizonte', 'MG', '30160-010', 'Rua da Bahia'),
('ana.oliveira@gmail.com', 'Ana Oliveira', 'Av. Beira Mar', '1500', 'Meireles', 'Fortaleza', 'CE', '60165-121', 'Av. Beira Mar'),
('carlos.pereira@outlook.com', 'Carlos Pereira', 'Rua XV de Novembro', '500', 'Centro', 'Curitiba', 'PR', '80020-310', 'Rua XV de Novembro'),
('lucas.ferreira@gmail.com', 'Lucas Ferreira', 'Av. Boa Viagem', '220', 'Boa Viagem', 'Recife', 'PE', '51020-000', 'Av. Boa Viagem'),
('juliana.costa@uol.com.br', 'Juliana Costa', 'Rua Chile', '10', 'Comércio', 'Salvador', 'BA', '40020-000', 'Rua Chile'),
('fernando.almeida@gmail.com', 'Fernando Almeida', 'Av. Afonso Pena', '1234', 'Centro', 'Campo Grande', 'MS', '79002-070', 'Av. Afonso Pena'),
('patricia.lima@gmail.com', 'Patrícia Lima', 'Rua da Aurora', '88', 'Santo Amaro', 'Recife', 'PE', '50050-000', 'Rua da Aurora'),
('roberto.gomes@bol.com.br', 'Roberto Gomes', 'Av. Ipiranga', '999', 'República', 'São Paulo', 'SP', '01040-000', 'Av. Ipiranga');

INSERT INTO TELEFONE (id_usuario, valor) VALUES 
(1, '(11) 99999-1111'), (2, '(21) 98888-2222'), (3, '(31) 97777-3333'), (4, '(85) 99988-4444'), (5, '(41) 99876-5555'),
(6, '(81) 98765-6666'), (7, '(71) 99654-7777'), (8, '(67) 99543-8888'), (9, '(81) 99432-9999'), (10, '(11) 99321-0000');

INSERT INTO COMPONENTE (nome_modelo, preco_estimado, id_marca) VALUES 
('Processador Core i5 12400F', 950.00, 1),
('Processador Ryzen 5 5600', 890.00, 2),
('Placa de Vídeo RTX 3060 12GB', 1800.00, 3),
('Placa Mãe B550M Aorus Elite', 850.00, 5),
('Memória RAM Fury Beast 8GB', 150.00, 8),
('SSD 980 PRO 1TB NVMe', 600.00, 9),
('Fonte CV650 650W', 350.00, 7),
('Placa de Vídeo RTX 4090', 10500.00, 3),
('Placa Mãe Z790 Wifi', 1200.00, 4),
('Cooler MasterLiquid ML240L', 400.00, 6);

INSERT INTO TEM_VALOR (id_componente, id_especificacao) VALUES 
(1, 1), (1, 2),
(2, 1), (2, 3),
(3, 4), (3, 5),
(5, 6), (5, 7),
(7, 9), (7, 5),
(6, 6),
(8, 4),
(9, 1),
(4, 8),
(10, 5);

INSERT INTO MONTAGEM (nome_montagem, id_usuario) VALUES 
('PC Gamer Custo Benefício', 1),
('Workstation Edição de Vídeo', 2),
('PC para Escritório Simples', 3),
('Servidor Doméstico', 4),
('PC High End 4K', 1),
('Setup Branco Minimalista', 5),
('PC para Streaming', 6),
('PC Gamer de Entrada', 7),
('Upgrade 2024', 8),
('PC para Inteligência Artificial', 9);

INSERT INTO INCLUI (id_montagem, id_componente, quantidade) VALUES 
(1, 1, 1), (1, 3, 1), (1, 5, 2),
(2, 2, 1), (2, 8, 1), (2, 6, 2),
(3, 1, 1), (3, 5, 1),
(5, 8, 1), (5, 9, 1),
(6, 2, 1), (6, 4, 1), (6, 7, 1),
(7, 2, 1), (7, 3, 1),
(8, 2, 1), (8, 5, 2),
(9, 6, 1),
(10, 8, 2);

INSERT INTO TOPICO_FORUM (titulo, id_usuario) VALUES 
('Qual melhor processador para jogos hoje?', 1),
('Meu PC não liga, acende luz da DRAM', 2),
('RTX 3060 ainda vale a pena em 2025?', 3),
('Dicas para cable management', 4),
('Qual fonte preciso para uma RTX 4090?', 5),
('Diferença entre DDR4 e DDR5 na prática', 6),
('Monitor ultrawide ou dois monitores normais?', 7),
('Temperatura do Ryzen 5 5600 está alta', 8),
('Recomendação de SSD NVMe barato', 9),
('Como atualizar a BIOS da Gigabyte?', 10);

INSERT INTO RESPOSTA_FORUM (texto_resposta, id_usuario, id_topico) VALUES 
('Para jogos hoje o Ryzen 5 5600 ou i5 12400F são o melhor custo benefício.', 2, 1),
('Tenta limpar os contatos da memória com borracha.', 3, 2),
('Sim, para 1080p ainda roda tudo no ultra.', 1, 3),
('Use abraçadeiras de velcro, ajuda muito.', 5, 4),
('Pelo menos uma de 850W Gold de boa qualidade.', 6, 5),
('Em jogos a diferença é pequena, mas em produtividade muda bastante.', 8, 6),
('Prefiro ultrawide pela imersão.', 2, 7),
('Verifica se o cooler está bem encaixado e a pasta térmica.', 1, 8),
('O Kingston NV2 costuma ter bom preço.', 4, 9),
('Baixa o arquivo no site e coloca no pendrive, use o Q-Flash.', 5, 10);
