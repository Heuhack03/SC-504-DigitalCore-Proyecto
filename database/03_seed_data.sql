-- Datos mínimos, sin contraseñas reales. Reemplace el hash solo mediante pd_crear_usuario.
insert into estados_registro values (seq_estados_registro.nextval, 'ACTIVO');
insert into estados_registro values (seq_estados_registro.nextval, 'INACTIVO');
insert into departamentos values (seq_departamentos.nextval, 1, 'Tecnologia');
insert into roles values (seq_roles.nextval, 1, 'ADMINISTRADOR', 'Administracion de la plataforma');
insert into roles values (seq_roles.nextval, 1, 'GESTOR', 'Atencion de casos');
insert into roles values (seq_roles.nextval, 1, 'USUARIO_FINAL', 'Solicitante de casos');
insert into mesas_ayuda values (seq_mesas_ayuda.nextval, 1, 'Soporte tecnico', 'Atencion de equipos y software');
insert into tipos_caso values (seq_tipos_caso.nextval, 1, 'INCIDENTE', 'Interrupcion no planificada');
insert into tipos_caso values (seq_tipos_caso.nextval, 1, 'SOLICITUD', 'Solicitud de servicio');
insert into categorias values (seq_categorias.nextval, 1, 1, 'Hardware', 'Equipo fisico');
insert into prioridades values (seq_prioridades.nextval, 1, 'CRITICA', 1, 1, 4);
insert into prioridades values (seq_prioridades.nextval, 1, 'ALTA', 2, 4, 8);
insert into prioridades values (seq_prioridades.nextval, 1, 'MEDIA', 3, 8, 24);
insert into prioridades values (seq_prioridades.nextval, 1, 'BAJA', 4, 24, 72);
insert into estados_caso values (seq_estados_caso.nextval, 1, 'ABIERTO', 'N');
insert into estados_caso values (seq_estados_caso.nextval, 1, 'EN_PROCESO', 'N');
insert into estados_caso values (seq_estados_caso.nextval, 1, 'CERRADO', 'S');
commit;
