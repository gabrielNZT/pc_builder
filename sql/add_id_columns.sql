ALTER TABLE tem_valor DROP CONSTRAINT tem_valor_pkey;
ALTER TABLE tem_valor ADD COLUMN id SERIAL PRIMARY KEY;
ALTER TABLE tem_valor ADD CONSTRAINT tem_valor_unique UNIQUE (id_componente, id_especificacao);

ALTER TABLE inclui DROP CONSTRAINT inclui_pkey;
ALTER TABLE inclui ADD COLUMN id SERIAL PRIMARY KEY;
ALTER TABLE inclui ADD CONSTRAINT inclui_unique UNIQUE (id_montagem, id_componente);
