# Escaneo de red desde Kali

## Objetivo
Comprobar que un escaneo de reconocimiento genera alertas en el SIEM sin 
saturarlo de ruido.

## Entorno
| Rol | Máquina | IP |
|---|---|---|
| Atacante | omni-kali | 192.168.15.164 |
| Objetivo | omnisoc-server | 192.168.15.122 |

## Pruebas

### Nmap
```bash
nmap -sS -p- 192.168.15.122
```
Pendiente: hora, resultado, regla disparada.

### Gobuster
```bash
gobuster dir -u http://192.168.15.122 -w /usr/share/wordlists/dirb/common.txt
```
- Peticiones enviadas: 4613
- Resultados: `.htaccess`, `.htpasswd`, `.hta`, `server-status` (403), `index.html` (200)
- Alertas generadas en Wazuh: ~4994

## Problema detectado: fatiga de alertas
El escaneo generó prácticamente una alerta por cada petición HTTP, en vez de 
agruparse en una sola alerta de volumen.

| Nivel (rule.level) | Nº de alertas |
|---|---|
| 5.5 | 1352 |
| 7 | 737 |
| 7.8 | 665 |
| 4.7 | 537 |
| 7.5 | 486 |
| 5.3 | 343 |
| 6.5 | 241 |
| 3.3 | 231 |
| 6.4 | 217 |
| (revisar nivel) | 185 |

Causa: la regla que salta no tiene frequency/timeframe, así que alerta línea a línea.

Mejora propuesta (RNF2): agrupar por umbral, por ejemplo "más de N errores 
403/404 en X segundos desde la misma IP → 1 alerta".

## Notas
El escaneo fue detectado, pero antes de dar el caso por cerrado hay que afinar 
la regla para evitar la fatiga de alertas.
