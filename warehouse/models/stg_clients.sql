select * from read_parquet('{{ env_var("NEXUS_RUNTIME") }}/silver/clients.parquet')
