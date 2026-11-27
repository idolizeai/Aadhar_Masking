const { validationResult } = require('express-validator');
const { spawn } = require('child_process');
const path = require('path');
const sequelize = require('../sequelize');

function generateRandomNumbers() {
  let randomNumbers = '';

  for (let i = 0; i < 4; i++) {
      const randomNumber = Math.floor(Math.random() * 10); // Generates a number between 0 and 100
      randomNumbers += randomNumber;
  }

  return randomNumbers;
}

function GenereateCallID() {
  const now = new Date();
  
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0'); // Months are zero-based
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');
  const milliseconds = String(now.getMilliseconds()).padStart(3, '0');
  
  return `${year}${month}${day}${hours}${minutes}${seconds}${milliseconds}${generateRandomNumbers()}`;
}

function CurrentDateTime() {
  const now = new Date();
  
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0'); // Months are zero-based
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');
  const milliseconds = String(now.getMilliseconds()).padStart(3, '0');
  
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}:${milliseconds}`;
}


function getFileExtension(filename) {
  const lastDotIndex = filename.lastIndexOf('.');
  if (lastDotIndex === -1) {
      return '';
  }
  return filename.slice(lastDotIndex + 1);
}

function errorResponse(message, details) {
  const response = {
    error: message || 'Internal server error'
  };

  if (process.env.NODE_ENV !== 'production') {
    response.details = details;
  }

  return response;
}

function extractErrorMessage(errorOutput, fallback) {
  const lines = String(errorOutput || '')
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);

  return lines[lines.length - 1] || fallback;
}


// New function to handle the specific POST request
exports.createSystemRequest = async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ errors: errors.array() });
  }

  const insertQuery = `
  INSERT INTO API_Audit_Log.dbo.Document_Masking_API_Log (Call_ID, Request_ID, File_Name, File_Type,System_Name, Call_DateTime)
  VALUES (?, ?, ?,?, ?, ?)`;

  const Call_ID = GenereateCallID();
  const Request_ID = req.body.request_id;
  const File_Name = req.body.filename;
  const File_Type = getFileExtension(File_Name);
  const System_Name = req.body.system_name;



  let insertqueryresult = await sequelize.query(insertQuery, {
    replacements: [Call_ID, Request_ID, File_Name, File_Type, System_Name, CurrentDateTime()]})

    console.log("----> insertqueryresult", insertqueryresult);

  const scriptPath = path.resolve(__dirname, '../maskModule/Main_Mask.py');

  const python = spawn('python', [scriptPath]);

  let resultData = '';
  let errorData = '';

  python.stdin.write(JSON.stringify(req.body));
  python.stdin.end();

  python.stdout.on('data', (data) => {
    resultData += data.toString();
  });

  python.stderr.on('data', (data) => {
    errorData += data.toString();
  });

  python.on('error', (err) => {
    // console.error(`Failed to start subprocess: ${err.message}`);
    res.status(500).json(errorResponse(
      err.message || 'Failed to start subprocess',
      err.stack
    ));
  });

  python.on('close', async (code) => {
    if (code !== 0) {
      return res.status(500).json(errorResponse(
        extractErrorMessage(errorData, 'Error processing data'),
        errorData
      ));
    }

    try {
      const processedData = JSON.parse(resultData.trim());
      console.log("----> processedData", processedData);
      
      const response = { "result": processedData['result'],"status": processedData['Status'] };

      
      if (processedData['Status'] === 'P') {
        const insertQuery = `Update API_Audit_Log.dbo.Document_Masking_API_Log Set Processing_Status='Sucessfull',Status='${processedData['Status']}',Response_DateTime='${CurrentDateTime()}',ADI_Cost='${processedData['PageCount']*0.06}',Page_Count='${processedData['PageCount']}'  Where Call_ID='${Call_ID}'`;
        await sequelize.query(insertQuery)
      }else{
        // const insertQuery = `Update API_Audit_Log.dbo.Document_Masking_API_Log Set Processing_Status='Sucessfull',Status='${processedData['Status']}',Response_DateTime='${CurrentDateTime()}',ADI_Cost='${processedData['PageCount']*0.06}',Page_Count='${processedData['PageCount']}',Failure_Remark='${processedData['result']}'  Where Call_ID='${Call_ID}'`;

        const insertQuery = `Update API_Audit_Log.dbo.Document_Masking_API_Log Set Processing_Status='Sucessfull',Status='${processedData['Status']}',Response_DateTime='${CurrentDateTime()}',ADI_Cost='${processedData['PageCount']*0.06}',Page_Count='${processedData['PageCount']}',Failure_Remark=''  Where Call_ID='${Call_ID}'`;
        await sequelize.query(insertQuery)
      }
        
      res.status(200).json(response);
    } catch (error) {
      // console.error(`Failed to parse JSON: ${error.message}`);
      res.status(500).json(errorResponse(
        error.message || 'Failed to parse JSON',
        error.stack
      ));
    }
  });
};
