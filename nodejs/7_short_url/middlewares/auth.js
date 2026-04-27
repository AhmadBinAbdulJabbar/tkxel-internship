const { getUser } = require("../service/auth");

function checkAuthentication(req, res, next) {
    // const authorizationHeaderValue= req.headers["authorization"];
    const tokenCookie= req.cookies?.token;
    if(!tokenCookie) {
        return next();
    }

    const token = tokenCookie;
    const user = getUser(token);
    if(user) {
        req.user = user;
    }
    return next();
}

function restrictTo(roles){
    return function(req, res, next) {
        if(!req.user) {
            return res.redirect("/login");
        }
        if(!roles.includes(req.user.role)) {
            return res.end("Unauthorized");
        }
        return next();
    };
}


// async function restrictToLoggedInUsersOnly(req, res, next) {
//     const userUid = req.cookies?.uid;

//     if(!userUid) {
//         return res.redirect("/login");
//     }

//     const user = getUser(userUid);
    
//     if(!user) {
//         return res.redirect("/login");
//     }

//     req.user = user;
//     next();
// }

// async function checkAuth(req, res, next) {
//     const userUid = req.cookies?.uid;

//     const user = getUser(userUid);
//     req.user = user;
//     next();
// }

module.exports = {
    checkAuthentication,
    restrictTo
};

