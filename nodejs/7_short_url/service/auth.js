// const sessionIdToUserIdMap = new Map();
const jwt = require('jsonwebtoken');
const secret = "Ahmad$123@$%^&*()_+";


// function setUser(id, user){
//     sessionIdToUserIdMap.set(id, user);
// }

// function setUser(id, user){
//     const payload = {
//         id,
//         ...user,
//     };
//     return jwt.sign(payload, secret);
// }

function setUser(user){
    return jwt.sign({
        _id: user._id,
        email: user.email,
        role: user.role,
    }, secret);
}


function getUser(token) {
    if(!token) {
        return null;
    }
    try {
        return jwt.verify(token, secret);
    } catch (error) {
        return null;
    }
}

module.exports = {
    setUser,
    getUser
};
