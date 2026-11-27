// src/middleware/auth.js

//const API_KEY = 'a97b6e6f1cbbdee2976f2ad387c2a511d48d3c2364887c2f56013d2e9c704fc6'; // Replace with your actual secure key

const API_KEY = process.env.API_KEY;


const authenticate = (req, res, next) => {
  const apiKey = req.headers['x-api-key']
  
  if (!apiKey) {
    return res.status(401).json({ error: 'API key is missing' });
  }

  if (apiKey !== API_KEY) {
    return res.status(403).json({ error: 'Invalid API key' });
  }

  next();
};

module.exports = authenticate;
