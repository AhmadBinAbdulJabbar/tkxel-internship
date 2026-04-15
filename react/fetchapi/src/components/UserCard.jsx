import React from "react";

const UserCard = (props) => {
    console.log(props.data);
    return (
        <div className="user-card">
            {/* <img className="user-img" src={} alt={props.data.name.first} /> */}
            <h3>{props.data.name.title} {props.data.name.first} {props.data.name.last}</h3>
            <p>{props.data.phone}</p>
            <p>{props.data.location.street.number} {props.data.location.street.name}, {props.data.location.city}, {props.data.location.state}, {props.data.location.country}</p>
        </div>
    )
}

export default UserCard;


