const { Sequelize } = require('sequelize');

// Only load dotenv locally — never in production/containers
if (process.env.NODE_ENV !== 'production') {
  require('dotenv').config();
}

// Validate required credentials are present — fail fast with a clear error
// instead of letting Sequelize/MSSQL throw a confusing downstream error later
const requiredEnvVars = ['DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DB_HOST'];
const missingVars = requiredEnvVars.filter((key) => !process.env[key]);

if (missingVars.length > 0) {
  console.error(`❌ Missing required environment variables: ${missingVars.join(', ')}`);
  throw new Error(`Missing required environment variables: ${missingVars.join(', ')}`);
}

const sequelize = new Sequelize(
  process.env.DB_NAME,
  process.env.DB_USER,
  process.env.DB_PASSWORD,
  {
    host: process.env.DB_HOST,
    port: process.env.DB_PORT ? parseInt(process.env.DB_PORT, 10) : 1433,
    dialect: 'mssql',
    dialectOptions: {
      options: {
        encrypt: true,
        enableArithAbort: true,
        validateServerCertificate: false,
        trustServerCertificate: true,
      },
    },
    logging: false,
  }
);

// Export the sequelize instance to be used in other modules
module.exports = sequelize;








// const { Sequelize } = require('sequelize');

// // Only load dotenv locally — never in production/containers
// if (process.env.NODE_ENV !== 'production') {
//   require('dotenv').config();
// }

// // Use your SQL Server's IP address
// const sequelize = new Sequelize(`${process.env.DB_NAME}`, `${process.env.DB_USER}`, `${process.env.DB_PASSWORD}`, {
//   host: `${process.env.DB_HOST}`, // Use your SQL Server IP address here
//   dialect: 'mssql',
//   dialectOptions: {
//     options: {
//       encrypt: true,  // for secure connections
//       enableArithAbort: true,
//       // Avoid setting serverName for IP address
//       validateServerCertificate: false, // Disable certificate validation
//       trustServerCertificate: true      // Trust the server certificate
//     },
//   },
//   logging: false, // Disable logging
// });

// // Export the sequelize instance to be used in other modules
// module.exports = sequelize;
