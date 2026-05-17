const express = require('express');
const { Pool } = require('pg');
const bcrypt = require('bcrypt');
const cors = require('cors');
const { enviarCorreoBienvenida } = require('./services/emailService');
const loginRoutes = require('./LoginApi');
const espacioRoutes = require('./Espacio');
const reservasRoutes = require('./Reservas');
const dashboardRoutes = require('./Dashboard');
require('dotenv').config();

const app = express();

app.use(cors());

app.use(express.json());

const pool = new Pool({
  connectionString: process.env.DATABASE_URL
});

app.get('/api/test', (req, res) => {
  res.status(200).json({ msg: "Backend conectado " });
});

app.get('/api/usuarios', async (req, res) => {
  try {
    const query = 'SELECT id_usuario, nombre, correo, rol FROM usuario ORDER BY nombre ASC';
    const result = await pool.query(query);
    res.status(200).json(result.rows);
  } catch (error) {
    console.error('Error al obtener usuarios:', error);
    res.status(500).json({ error: "Error al obtener usuarios: " + error.message });
  }
});

app.post('/api/usuarios', async (req, res) => {
  const { nombre, correo, rol } = req.body;

  if (!nombre || !correo || !rol) {
    return res.status(400).json({ error: 'El nombre, correo y rol son requeridos' });
  }

  const passwordTemporal = Math.random().toString(36).slice(-8);

  try {
    const checkQuery = 'SELECT id_usuario FROM usuario WHERE correo = $1';
    const checkResult = await pool.query(checkQuery, [correo]);
    
    if (checkResult.rows.length > 0) {
      return res.status(409).json({ error: 'El correo ya está registrado en el sistema' });
    }

    const hashedPassword = await bcrypt.hash(passwordTemporal, 10);

    const query = 'INSERT INTO usuario (nombre, correo, contrasena, rol) VALUES ($1, $2, $3, $4) RETURNING id_usuario';
    const values = [nombre, correo, hashedPassword, rol];
    
    await pool.query(query, values);

    let correoEnviado = true;
    try {
      await enviarCorreoBienvenida(correo, nombre, passwordTemporal);
    } catch (emailError) {
      correoEnviado = false;
      console.error('Usuario creado, pero no se pudo enviar el correo:', emailError);
    }

    res.status(201).json({ 
      msg: correoEnviado ? "Usuario creado y correo enviado" : "Usuario creado, pero no se pudo enviar el correo",
      correoEnviado,
      correo: correo
    });
  } catch (error) {
    console.error('Error al crear usuario:', error);
    res.status(500).json({ error: "Error al crear usuario: " + error.message });
  }
});

loginRoutes(app, pool);
espacioRoutes(app, pool);
reservasRoutes(app, pool);
dashboardRoutes(app, pool);

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Servidor ejecutándose en puerto ${PORT}`);
});

module.exports = app;
