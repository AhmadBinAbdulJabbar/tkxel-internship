const http = require('http');
const util = require('util');
const fs = require('fs');
const url = require('url');

const myServer = http.createServer((req,res) => {
    if(req.url === "/favicon.ico") return res.end();
    // console.log("Hew Req Rec.");
    // console.log(req.headers);
    // console.log(req);

    // didn't work, because req is a stream, and we can't just send it back as a response
    // res.end(req);
    // res.writeHead(200, {"Content-Type": "text/plain"});
    // res.end(util.inspect(req, {depth: 0}));


    // this works, but it's not very useful, because it only gives us the basic information about the request, and not the body of the request
    // const info = {
    //     method: req.method,
    //     url: req.url,
    //     headers: req.headers,
    //     httpVersion: req.httpVersion,
    //     ip: req.socket.remoteAddress,
    //     port: req.socket.remotePort
    // };

    // res.writeHead(200, {"Content-Type": "application/json"});
    // res.end(JSON.stringify(info));


    const log = `${Date.now()}: ${req.url}: ${req.method}: New Req Received\n`;
    const myUrl = url.parse(req.url, true);
    // console.log(myUrl);



    fs.appendFile("log.txt", log, (err, data) => {
        // res.end("Hello from Server Again");
        // switch (req.url) {
        //     case '/':
        //         res.end("Home Page");
        //         break;
        //     case '/about':
        //         res.end("I am Ahmad Bin Abdul jabbar.");
        //         break;
        //     default:
        //         res.end("404 Page Not Found");
        //         break;
        // }


        switch (myUrl.pathname) {
            case '/':
                if(req.method === "GET") res.end("Home Page");
                // res.end("Home Page");
                break;
            case '/about':
                const username = myUrl.query.myname || "Guest";
                res.end(`Hi, ${username}.`);
                break;
            case '/contact':
                res.end("Contact Page");
                break;
            case "/search":
                const search = myUrl.query.search_query;
                res.end("Here are your results for: " + search);
                break;
            case "/signup":
                if(req.method === "GET") res.end("This is a signup Form");
                else if(req.method === "POST") res.end("Signup Successful");
            default:
                res.end("404 Page Not Found");
                break;
        }
    })

})

myServer.listen(8000, () => console.log("server started!"));


