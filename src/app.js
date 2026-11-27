const express = require('express');
const bodyParser = require('body-parser');
const https = require('https');
// const http = require('http');
const fs = require('fs');
const routes = require('./routes');

const app = express();
const port = 443;
// const port = 5000;

app.disable('x-powered-by');

const options = {
  key: fs.readFileSync('/etc/tls/tls.key'),
  cert: fs.readFileSync('/etc/tls/tls.crt')
};

// const options = {
//   key: fs.readFileSync('src/tls.key'),
//   cert: fs.readFileSync('src/tls.crt')
// };

// Middleware
app.use(bodyParser.json({ limit: '50mb' })); // Set the limit to 10mb or a suitable value for your needs



// Use routes
app.use('/aadhaarmaskws', routes);

// Return a consistent JSON error without exposing stack traces in production.
app.use((err, req, res, next) => {
  console.error(err);

  const statusCode = err.statusCode || err.status || 500;
  const response = {
    error: err.message || 'Internal server error'
  };

  if (process.env.NODE_ENV !== 'production') {
    response.details = err.stack;
  }

  res.status(statusCode).json(response);
});

// Start the server
https.createServer(options, app).listen(port, () => {
  console.log(`Server is running on https://azureaadharmaskp.tatacapital.com:${port}`);
  console.log(`NODE_ENV: ${process.env.NODE_ENV}`);
});


// Starts the server
// http.createServer(options, app).listen(port, () => {
//   console.log(`Server is running on http://localhost:${port}`);
//   console.log("process.env.NODE_ENV",process.env.NODE_ENV);
//   console.log("process.env.DB_HOST",process.env.DB_HOST);
//   console.log("process.env.DB_PORT",process.env.DB_PORT);
//   console.log("process.env.DB_NAME",process.env.DB_NAME);
//   console.log("process.env.DB_USER",process.env.DB_USER);
//   console.log("process.env.DB_PASSWORD",process.env.DB_PASSWORD);
//   console.log("process.env.API_KEY",process.env.API_KEY);
// });