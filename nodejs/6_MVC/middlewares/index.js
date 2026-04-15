const fs = require('fs');

function logReqRes(filename) {
  return (req, res, next) => {
    fs.appendFile(
      filename,
      `${Date.now()} - ip ${req.ip} ${req.method} ${req.path}\n`,
      (err, data) => {
        if (err) {
          console.log("Error writing to log file", err);
        }
        next();
      },
    );
  };
}

module.exports = {
    logReqRes,
};
