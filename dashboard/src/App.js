import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [servicios, setServicios] = useState([]);
  const [alertas, setAlertas] = useState([]);
  const [ipsBloqueadas, setIpsBloqueadas] = useState([]);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    cargarDatos();
    const intervalo = setInterval(cargarDatos, 5000);
    return () => clearInterval(intervalo);
  }, []);

  const cargarDatos = async () => {
    try {
      const respuesta = await axios.get('http://100.84.112.107:5000/api/estado');
      setServicios(respuesta.data.servicios || []);
      setAlertas(respuesta.data.alertas || []);
      setIpsBloqueadas(respuesta.data.ips_bloqueadas || []);
      setCargando(false);
    } catch (error) {
      console.error('Error al cargar datos:', error);
      setCargando(false);
    }
  };

  const bloquearIp = async (ip, motivo) => {
    try {
      await axios.post('http://100.84.112.107:5000/api/bloquear', { ip, motivo });
      cargarDatos();
    } catch (error) {
      console.error('Error al bloquear IP:', error);
    }
  };

  const reiniciarServicio = async (servicio) => {
    try {
      await axios.post('http://100.84.112.107:5000/api/reiniciar', { servicio });
      cargarDatos();
    } catch (error) {
      console.error('Error al reiniciar servicio:', error);
    }
  };

  // Función para determinar el color según el motivo
  const getColorByMotivo = (motivo) => {
    const motivoLower = motivo.toLowerCase();
    if (motivoLower.includes('ataque') || motivoLower.includes('fuerza bruta') || motivoLower.includes('bruta')) {
      return 'rojo-ataque';
    }
    if (motivoLower.includes('escaneo') || motivoLower.includes('intrusion') || motivoLower.includes('intrusión')) {
      return 'naranja-escaneo';
    }
    if (motivoLower.includes('manual') || motivoLower.includes('dashboard')) {
      return 'verde-manual';
    }
    if (motivoLower.includes('reincidencia')) {
      return 'amarillo-reincidencia';
    }
    return 'gris-default';
  };

  // Función para obtener el icono según el motivo
  const getIconoByMotivo = (motivo) => {
    const motivoLower = motivo.toLowerCase();
    if (motivoLower.includes('ataque') || motivoLower.includes('fuerza bruta')) return '🔴';
    if (motivoLower.includes('escaneo') || motivoLower.includes('intrusion')) return '🟠';
    if (motivoLower.includes('manual') || motivoLower.includes('dashboard')) return '🟢';
    if (motivoLower.includes('reincidencia')) return '🟡';
    return '⚪';
  };

  if (cargando) {
    return <div className="cargando">Cargando dashboard...</div>;
  }

  return (
    <div className="dashboard">
      <header className="header">
        <h1>JoshDetects</h1>
        <p>Sistema de monitorizacion y respuesta automatica</p>
      </header>

      <div className="panel-servicios">
        <h2>Estado de los Servicios</h2>
        <div className="tarjetas">
          {servicios.map((servicio, index) => (
            <div key={index} className={`tarjeta ${servicio.estado ? 'ok' : 'error'}`}>
              <div className="tarjeta-nombre">{servicio.nombre}</div>
              <div className="tarjeta-estado">
                {servicio.estado ? 'Funcionando' : 'Caido'}
              </div>
              <button 
                className="btn-reiniciar"
                onClick={() => reiniciarServicio(servicio.nombre.toLowerCase())}
              >
                Reiniciar
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="panel-alertas">
        <h2>Ultimas Alertas</h2>
        {alertas.length === 0 ? (
          <p className="sin-datos">No hay alertas recientes</p>
        ) : (
          <ul className="lista-alertas">
            {alertas.map((alerta, index) => (
              <li key={index} className="alerta-item">
                <span className="alerta-icono">⚠️</span>
                {alerta}
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="panel-ips">
        <h2>IPs Bloqueadas</h2>
        {ipsBloqueadas.length === 0 ? (
          <p className="sin-datos">No hay IPs bloqueadas</p>
        ) : (
          <table className="tabla-ips">
            <thead>
              <tr>
                <th>Direccion IP</th>
                <th>Fecha de bloqueo</th>
                <th>Motivo</th>
                <th>Accion</th>
              </tr>
            </thead>
            <tbody>
              {ipsBloqueadas.map((ip, index) => (
                <tr key={index} className={getColorByMotivo(ip.motivo || '')}>
                  <td className="ip-celda">{ip.direccion}</td>
                  <td className="fecha-celda">{ip.fecha}</td>
                  <td className="motivo-celda">
                    <span className="motivo-icono">{getIconoByMotivo(ip.motivo || '')}</span>
                    {ip.motivo || 'No especificado'}
                  </td>
                  <td>
                    <button 
                      className="btn-bloquear"
                      onClick={() => bloquearIp(ip.direccion, 'Reincidencia detectada - Intento de nuevo acceso')}
                    >
                      Bloquear de nuevo
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default App;