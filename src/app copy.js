const express = require('express');
const bodyParser = require('body-parser');
const https = require('https');
const fs = require('fs');
const routes = require('./routes');

const app = express();
const port = 443;

const options = {
  key: fs.readFileSync('/etc/tls/tls.key'),
  cert: fs.readFileSync('/etc/tls/tls.crt')
};



// Middleware
app.use(bodyParser.json({ limit: '10mb' })); // Set the limit to 10mb or a suitable value for your needs

// Use routes
app.use('/aadhaarmaskws', routes);

// Start the server
https.createServer(options, app).listen(port, () => {
  console.log(`Server is running on https://azureaadharmaskp.tatacapital.com:${port}`);
});


// app.listen(port, () => {
//   console.log(`Server is running on http://localhost:${port}`);
// });
