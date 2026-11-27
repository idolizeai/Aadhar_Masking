const express = require('express');
const { body } = require('express-validator');
const router = express.Router();
const itemController = require('../controllers/itemController');
const authenticate = require('../middleware/auth'); // Import the middleware

// Apply the middleware to the route
router.post(
  '/aadhaarmask/maskapi',
  authenticate,
  [
    body('system_name').notEmpty().withMessage('System name is required'),
    body('request_id').notEmpty().withMessage('Request ID is required'),
    body('filename').notEmpty().withMessage('Filename is required'),
    body('filedata').notEmpty().withMessage('File data is required')
  ],
  itemController.createSystemRequest
);

module.exports = router;
