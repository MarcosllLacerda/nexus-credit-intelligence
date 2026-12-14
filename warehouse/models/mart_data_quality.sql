select field, missing, distinct_count, min, max, negative, zero
from (
  select unnest(fields, recursive := true) from
  read_json('{{ env_var("NEXUS_RUNTIME") }}/silver/quality.json',
  columns = {fields: 'STRUCT(field VARCHAR, missing BIGINT, "distinct" BIGINT, min BIGINT, max BIGINT, negative BIGINT, zero BIGINT)[]'})
) source_fields(field, missing, distinct_count, min, max, negative, zero)
