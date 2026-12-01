<div align="center">
  <img src="blue-team/apache2/www/assets/img/favicon.png" width="145" alt="Logo de Omni-SOC">
  <h1>Omni-SOC</h1>
  <p><strong>Detect. Protect. Respond.</strong></p>
  <p>Laboratorio de Security Operations Center para la monitorización, detección y respuesta ante incidentes en una infraestructura pyme simulada.</p>
  <p>
    <img alt="ASIR" src="https://img.shields.io/badge/ASIR-Proyecto%20intermodular-2563eb?style=flat-square">
    <img alt="Estado" src="https://img.shields.io/badge/Estado-En%20desarrollo-2563eb?style=flat-square">
    <img alt="Licencia MIT" src="https://img.shields.io/badge/Licencia-MIT-64748b?style=flat-square">
  </p>
  <p>
    <a href="#arquitectura">Arquitectura</a> ·
    <a href="#portal-y-dashboard">Dashboard</a> ·
    <a href="#validación-y-pruebas">Pruebas</a> ·
    <a href="#documentación">Documentación</a> ·
    <a href="https://github.com/orgs/Omni-SOC/projects/2">Kanban</a>
  </p>
</div>

---

## Sobre el proyecto

**Omni-SOC** nace como proyecto intermodular de segundo curso de Administración de Sistemas Informáticos en Red (ASIR) del INS Puig Castellar, curso 2026/2027.

El objetivo es reproducir, con herramientas de código abierto, las funciones básicas de un centro de operaciones de seguridad en un entorno controlado: centralizar eventos, detectar actividad anómala, monitorizar servicios y documentar la respuesta a incidentes.

Es un laboratorio académico orientado a sistemas, redes, seguridad defensiva y automatización, no un SOC de producción.

## Capacidades

| Área | Funcionalidad |
|---|---|
| SIEM | Wazuh Manager, Indexer, Dashboard y agentes |
| IDS | Suricata con reglas de detección de tráfico ICMP y posibles escaneos SYN |
| Centralización | Recepción de logs mediante rsyslog |
| Hardening | UFW, SSH con clave pública, Fail2ban y restricción de puertos Docker |
| Infraestructura | DNS con Bind9, DHCP con Kea y virtualización |
| Monitorización | API Flask, métricas del servidor y estado de servicios |
| Portal | Interfaz centralizada con acceso a herramientas y planificación |
| Validación | Escenarios de prueba autorizados desde el cliente y Kali Linux |

## Arquitectura

El laboratorio consta de **tres máquinas virtuales**. Wazuh y Suricata comparten el servidor Linux.

```mermaid
flowchart LR
    C[Cliente Linux]
    K[Kali Linux]
    B[Navegador]
    subgraph S[Servidor Linux - Omni-SOC]
        U[Firewall UFW]
        N[Bind9 / Kea]
        L[rsyslog]
        I[Suricata IDS]
        E[eve.json]
        A[Agente Wazuh]
        subgraph W[Docker Compose]
            M[Wazuh Manager] --> X[Wazuh Indexer] --> D[Wazuh Dashboard]
        end
        H[Apache2 - Portal web]
        F[API Flask - localhost]
        T[Métricas y servicios]
        U --> N
        U --> H
        I --> E --> A --> M
        H -->|/api| F
        E --> F
        T --> F
    end
    C --> U
    C -->|Logs| L
    C -->|Agente| M
    K -->|Tráfico de prueba| I
    B --> H
    B -->|HTTPS| D
```

*Diagrama lógico simplificado; no representa todas las interfaces ni reglas de red.*

| Máquina | Rol |
|---|---|
| Servidor Linux | Servicios de red, firewall, IDS, SIEM, logs y portal |
| Cliente Linux | Consumo de servicios, agente Wazuh y generación de actividad |
| Kali Linux | Pruebas de seguridad dentro del laboratorio |

Consulta la [arquitectura detallada](docs/estructura.md) y el [diagrama de red versionado](docs/img/diagrama-red.png), que debe contrastarse con la topología efectiva antes de utilizarlo para desplegar.

## Stack tecnológico

<div align="center">
  <img alt="Linux" src="https://img.shields.io/badge/Linux-172033?style=for-the-badge&logo=linux&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-172033?style=for-the-badge&logo=docker&logoColor=2496ED">
  <img alt="Wazuh" src="https://img.shields.io/badge/Wazuh-172033?style=for-the-badge">
  <img alt="Suricata" src="https://img.shields.io/badge/Suricata-172033?style=for-the-badge">
  <img alt="Python" src="https://img.shields.io/badge/Python-172033?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-172033?style=for-the-badge&logo=flask&logoColor=white">
  <img alt="Apache" src="https://img.shields.io/badge/Apache-172033?style=for-the-badge&logo=apache&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-172033?style=for-the-badge&logo=javascript&logoColor=F7DF1E">
</div>

También se utilizan HTML, CSS, Bash, Bind9, Kea, rsyslog, UFW y Fail2ban. Ansible está previsto para la automatización.

## Portal y dashboard

Omni-SOC dispone de una interfaz propia desarrollada con HTML, CSS y JavaScript, servida por Apache2. El portal ofrece acceso al dashboard, Wazuh, GitHub y el Kanban.

El dashboard obtiene datos reales de la API:

- Uso de CPU, RAM y almacenamiento.
- Estado de Apache2, Suricata, Fail2ban y los tres contenedores Wazuh.
- Alertas recientes de Suricata con origen, destino, firma y prioridad.
- Actualización automática cinco segundos después de finalizar cada consulta.
- Indicadores de error y estados desconocidos cuando faltan datos.

**Código:** [portal web](blue-team/apache2/www/) · [dashboard](blue-team/apache2/www/dashboard/) · [API Flask](monitorizacion/api/).

### API de monitorización

| Método | Endpoint | Función |
|---|---|---|
| GET | `/api` | Información y rutas disponibles |
| GET | `/api/health` | Estado y fecha de respuesta de la API |
| GET | `/api/services` | Servicios systemd y contenedores Wazuh |
| GET | `/api/system` | Métricas CPU, RAM y disco |
| GET | `/api/alerts` | Hasta 20 alertas recientes de Suricata |

Flask escucha en localhost (puerto 5000) y Apache actúa como proxy inverso. Las alertas del dashboard propio proceden de Suricata; para consultar el SIEM completo se utiliza Wazuh Dashboard.

**Limitaciones:** el lector conserva las últimas 500 líneas en memoria y devuelve una lista vacía si no puede leer el registro. Una lista vacía no demuestra ausencia de amenazas. La consulta de Docker depende de un script local de solo consulta y permisos específicos; un fallo puede producir estados desconocidos.

La API y el dashboard están destinados a equipos autorizados del laboratorio. El filtrado por IP no sustituye a la autenticación ni al cifrado HTTPS. No deben exponerse a Internet con la configuración actual.

## Seguridad y hardening

| Control | Estado |
|---|---|
| UFW y reducción de puertos expuestos | Aplicado |
| API e indexer de Wazuh limitados a localhost mediante override Docker | Aplicado |
| Publicación UDP/514 retirada del manager | Aplicado |
| SSH con Ed25519 y límite de intentos | Verificado |
| Acceso root mediante contraseña prohibido | Verificado |
| Fail2ban con jail SSH | Activo; prueba de bloqueo pendiente |
| Autenticación SSH por contraseña | Habilitada; revisar tras validar accesos |
| Actualizaciones de seguridad | Pendientes de revisión y aplicación planificada |

La recepción de syslog TCP/514 se realiza por separado mediante rsyslog en el host.

Más información: [resumen de hardening](docs/security/overview.md) · [SSH y Fail2ban](docs/security/hardening-ssh-fail2ban.md) · [override Docker](infra/wazuh/compose.hardening.yml).

## Validación y pruebas

| Escenario | Evidencia / estado |
|---|---|
| Detección ICMP (SID 1000001) | Regla local y flujo Suricata → Wazuh comprobados en el laboratorio |
| Posible escaneo SYN (SID 1000002) | Regla local y detección comprobadas durante pruebas controladas |
| Centralización de logs | Recepción de eventos desde el cliente comprobada |
| API de monitorización | Endpoints consultados en el servidor; tres pruebas unitarias ejecutadas |
| Bloqueo de intentos SSH | Pendiente de prueba controlada con Fail2ban |
| Malware de prueba y respuesta a incidentes | Pendientes de validación y documentación |

Consulta el [procedimiento de validación ICMP](docs/icmp-alert-validation.md) y las [reglas de Suricata](monitorizacion/suricata/rules/local.rules). Las pruebas ofensivas se realizan exclusivamente contra equipos propios y autorizados del laboratorio.

## Estructura del repositorio

```text
Omni-SOC/
├── blue-team/
│   ├── apache2/            # Portal, dashboard y configuración Apache
│   ├── bind9/              # DNS
│   ├── kea/                # DHCP
│   └── ufw/                # Firewall
├── monitorizacion/
│   ├── api/                # API Flask y pruebas unitarias
│   ├── rsyslog/            # Centralización de logs
│   ├── suricata/           # IDS y reglas locales
│   └── wazuh/              # SIEM y configuración
├── red-team/               # Escenarios controlados y evidencias
├── infra/wazuh/            # Override de hardening Docker
├── scripts/                # Auditoría, backup y sincronización
├── docs/                   # Arquitectura, procedimientos y seguridad
└── LICENSE
```

## Puesta en marcha y comprobaciones

El repositorio documenta un laboratorio en funcionamiento; **todavía no proporciona un instalador completo y reproducible desde cero**.

### Obtener el código

```bash
git clone https://github.com/Omni-SOC/Omni-SOC.git
cd Omni-SOC
```

Para reproducir el entorno se necesitan las tres máquinas, los servicios correspondientes, los certificados y secretos de Wazuh preparados localmente, Apache con proxy inverso y los permisos necesarios para la API.

### Validar el override Wazuh

Desde el directorio del Compose original, `docker-compose/wazuh-docker/single-node` dentro del repositorio:

```bash
docker compose -f docker-compose.yml -f ../../../infra/wazuh/compose.hardening.yml config --quiet
```

Después de comprobar la configuración y preparar las credenciales y certificados locales:

```bash
docker compose -f docker-compose.yml -f ../../../infra/wazuh/compose.hardening.yml up -d
```

El override complementa el Compose original: restringe la API y el indexer a localhost, retira la publicación UDP/514 del manager y conserva los puertos de agentes y del Dashboard HTTPS.

### Comprobar la API en el servidor

Con Apache y la API ya desplegados:

```bash
curl -fsS http://127.0.0.1/api/health
curl -fsS http://127.0.0.1/api/services
curl -fsS http://127.0.0.1/api/system
curl -fsS http://127.0.0.1/api/alerts
```

Pruebas unitarias desde `monitorizacion/api/`, utilizando el entorno Python que tiene Flask instalado:

```bash
python -m unittest discover -s tests -v
```

Los scripts `auditar.sh`, `backup.sh` y `subir.sh` se encuentran en [scripts/](scripts/). Antes de sincronizar configuraciones, utilizar `./scripts/subir.sh --ver` y revisar el resultado.

## Documentación

| Recurso | Contenido |
|---|---|
| [Propuesta](docs/propuesta.md) | Problema, objetivos y alcance inicial |
| [Arquitectura](docs/estructura.md) | Máquinas, servicios y organización |
| [Diagrama de red](docs/img/diagrama-red.png) | Topología versionada |
| [Hardening](docs/security/overview.md) | Controles y comprobaciones |
| [SSH y Fail2ban](docs/security/hardening-ssh-fail2ban.md) | Configuración y validación |
| [Detección ICMP](docs/icmp-alert-validation.md) | Prueba del flujo IDS → SIEM |
| [Kanban](https://github.com/orgs/Omni-SOC/projects/2) | Planificación y seguimiento |

## Roadmap

- [x] Infraestructura virtualizada y servicios de red.
- [x] Despliegue de Wazuh, Suricata y centralización de logs.
- [x] Reglas propias de detección y primeras validaciones.
- [x] Primera versión del portal, dashboard y API.
- [ ] Finalizar hardening y validar el bloqueo con Fail2ban.
- [ ] Documentar instalación de Apache, API y permisos locales de monitorización.
- [ ] Automatizar y reproducir el despliegue mediante Ansible.
- [ ] Documentar procedimientos de respuesta y pruebas finales.
- [ ] Completar memoria técnica y defensa del proyecto.

## Equipo

| Autor | GitHub |
|---|---|
| Iván Vivar Tirado | [@ivanvivartirado](https://github.com/ivanvivartirado) |
| Iker Sánchez Fuentes | [@ikeersf](https://github.com/ikeersf) |

**Centro:** INS Puig Castellar · **Ciclo:** ASIR · **Curso:** 2026/2027.

## Colaboración y seguridad del repositorio

El desarrollo se centraliza en `main`. Sincronizar los cambios antes de trabajar y revisar los archivos que se publican. No incluir logs reales, datos personales, tokens, contraseñas, archivos `.env` operativos, claves privadas ni capturas con información sensible. Documentar y validar las modificaciones de infraestructura antes de darlas por finalizadas.

## Licencia

El código del proyecto se publica bajo la [licencia MIT](LICENSE). Las herramientas de terceros conservan sus propias licencias.

---

<div align="center">
  <strong>Omni-SOC</strong><br>
  Learn security by building it.
</div>
