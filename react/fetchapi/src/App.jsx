import { useState, useEffect } from 'react'
import { getPosts, getRamdomUser } from "./api/index";
import PostCard from './components/PostCard';
import UserCard from "./components/UserCard";
import './App.css'

function App() {
const [data, setData] = useState(null);
const [userData, setUserData] = useState(null);

  useEffect(() => {
    getPosts().then(post => setData(post));
  }, []);


  useEffect(() => {
    getRamdomUser().then((user) => setUserData(user.results[0]));
  }, [])

  const refresh = () => {
    getRamdomUser().then((user) => setUserData(user.results[0]));
  }

  console.log(userData);
  return (
    <div className='App'>
      {userData && <UserCard data={userData} />}
      <button onClick={refresh}>Refresh User </button>
      {
        data ? data.map(e => <PostCard title={e.title} body={e.body} />) : <p>No Data</p>
      }
    </div>
  )
}

export default App
