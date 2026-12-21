-- Dados das redes para o parceiro do gestor (spec 20261220-1500-parceiros-gestor, design §2a).
-- NÃO foi executado. Escreve no banco do EduTrilha: rodar primeiro no banco local, e em produção só com confirmação.
-- Idempotente: pode ser repetido. Códigos IBGE conferidos pelo nome em observatorio.municipios (Maceió 2704302,
-- Murici 2705507, Palmeira dos Índios 2706307); nunca de memória.

BEGIN;

-- 1) Maceió já existe, sem código IBGE.
UPDATE identidade.redes
   SET codigo_ibge = '2704302', updated_at = now()
 WHERE esfera = 'MUNICIPAL' AND uf = 'AL' AND municipio = 'Maceió'
   AND deleted_at IS NULL AND codigo_ibge IS NULL;

-- 2) Redes que ainda não existem (só se não houver rede com o mesmo código ou nome).
INSERT INTO identidade.redes (id, esfera, nome, uf, municipio, codigo_ibge)
SELECT gen_random_uuid(), 'MUNICIPAL', v.nome, 'AL', v.municipio, v.codigo
  FROM (VALUES
        ('Rede Municipal de Murici', 'Murici', '2705507'),
        ('Rede Municipal de Palmeira dos Índios', 'Palmeira dos Índios', '2706307')
       ) AS v(nome, municipio, codigo)
 WHERE NOT EXISTS (SELECT 1 FROM identidade.redes r
                    WHERE r.deleted_at IS NULL AND (r.codigo_ibge = v.codigo OR r.nome = v.nome));

-- 3) Conferência: as quatro redes devem aparecer, as três municipais com código.
SELECT esfera, nome, uf, municipio, codigo_ibge FROM identidade.redes
 WHERE deleted_at IS NULL AND uf = 'AL' ORDER BY esfera, municipio;

COMMIT;
