-- Modelo físico aprobado en el Avance 1 (14 tablas).

create table estados_registro (
  id_estado_registro number(10) primary key,
  nombre varchar2(20) not null unique
);

create table departamentos (
  id_departamento number(10) primary key,
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(100) not null unique
);

create table roles (
  id_rol number(10) primary key,
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(50) not null unique,
  descripcion varchar2(200)
);

create table mesas_ayuda (
  id_mesa number(10) primary key,
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(100) not null unique,
  descripcion varchar2(200)
);

create table usuarios (
  id_usuario number(10) primary key,
  id_rol number(10) not null references roles(id_rol),
  id_departamento number(10) not null references departamentos(id_departamento),
  id_mesa number(10) references mesas_ayuda(id_mesa),
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  cedula varchar2(20) not null unique,
  nombre varchar2(50) not null,
  primer_apellido varchar2(50) not null,
  segundo_apellido varchar2(50),
  correo varchar2(150) not null unique,
  telefono varchar2(20),
  password_hash varchar2(255) not null,
  fecha_registro date not null
);

create table tipos_caso (
  id_tipo_caso number(10) primary key,
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(50) not null unique,
  descripcion varchar2(200)
);

create table categorias (
  id_categoria number(10) primary key,
  id_mesa number(10) not null references mesas_ayuda(id_mesa),
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(100) not null,
  descripcion varchar2(200),
  constraint uq_categoria_mesa unique (id_mesa, nombre)
);

create table prioridades (
  id_prioridad number(10) primary key,
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(30) not null unique,
  nivel number(1) not null unique check (nivel between 1 and 5),
  horas_respuesta number(4) not null check (horas_respuesta > 0),
  horas_resolucion number(4) not null check (horas_resolucion > 0)
);

create table estados_caso (
  id_estado_caso number(10) primary key,
  id_estado_registro number(10) not null references estados_registro(id_estado_registro),
  nombre varchar2(30) not null unique,
  es_final char(1) not null check (es_final in ('S', 'N'))
);

create table casos (
  id_caso number(10) primary key,
  id_tipo_caso number(10) not null references tipos_caso(id_tipo_caso),
  id_categoria number(10) not null references categorias(id_categoria),
  id_prioridad number(10) not null references prioridades(id_prioridad),
  id_estado_caso number(10) not null references estados_caso(id_estado_caso),
  id_solicitante number(10) not null references usuarios(id_usuario),
  id_gestor number(10) references usuarios(id_usuario),
  id_ultimo_modificador number(10) references usuarios(id_usuario),
  titulo varchar2(150) not null,
  descripcion varchar2(4000) not null,
  fecha_creacion date not null,
  fecha_primera_respuesta date,
  fecha_cierre date,
  fecha_modificacion date not null,
  constraint ck_caso_fechas check (fecha_cierre is null or fecha_cierre >= fecha_creacion)
);

create table comentarios_caso (
  id_comentario number(10) primary key,
  id_caso number(10) not null references casos(id_caso),
  id_usuario number(10) not null references usuarios(id_usuario),
  comentario varchar2(4000) not null,
  es_interno char(1) not null check (es_interno in ('S', 'N')),
  fecha date not null
);

create table encuestas_satisfaccion (
  id_caso number(10) primary key references casos(id_caso),
  calificacion number(1) not null check (calificacion between 1 and 5),
  comentario varchar2(500),
  fecha date not null
);

create table historial_caso (
  id_historial number(10) primary key,
  id_caso number(10) not null references casos(id_caso),
  id_usuario number(10) references usuarios(id_usuario),
  campo_modificado varchar2(50) not null,
  valor_anterior varchar2(200),
  valor_nuevo varchar2(200),
  fecha date not null
);

create table auditoria_sistema (
  id_auditoria number(10) primary key,
  id_usuario number(10) references usuarios(id_usuario),
  fecha_evento date not null,
  accion varchar2(30) not null,
  tabla_afectada varchar2(50) not null,
  id_registro number(10),
  detalle varchar2(500)
);
