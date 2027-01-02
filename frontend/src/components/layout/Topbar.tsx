import "./layout.css";
import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Menu, Search, Bell, ChevronDown, UserRound, Settings, LogOut } from "lucide-react";
import { authApi } from "../../services/api";
import { LogoutDialog } from "../common/UiStates";

interface TopbarProps {
  onMenuClick: () => void;
  title?: string;
}

export default function Topbar({ onMenuClick, title = "Admin Dashboard" }: TopbarProps) {
  const location=useLocation();const role=location.pathname.startsWith("/student")?"student":location.pathname.startsWith("/instructor")?"instructor":"admin";const base=`/${role}`;const [open,setOpen]=useState(false);const [logout,setLogout]=useState(false);const [profile,setProfile]=useState<{first_name:string;last_name:string;email:string}|null>(null);
  useEffect(()=>{authApi.get("/me/").then(r=>setProfile(r.data)).catch(()=>{})},[]);
  useEffect(()=>{setOpen(false)},[location.pathname]);
  const name=profile?`${profile.first_name||""} ${profile.last_name||""}`.trim()||"Account":role==="admin"?"Administrator":role==="student"?"Student":"Instructor";
  return (
    <header className="topbar">
      <div className="topbar-left">
        <button className="menu-toggle" onClick={onMenuClick}>
          <Menu size={22} />
        </button>
        <h3>{title}</h3>
      </div>

      <div className="topbar-right">
        <div className="topbar-search">
          <Search size={17} />
          <input placeholder="Search..." aria-label="Search" />
        </div>

        <button className="topbar-icon" aria-label="Notifications">
          <Bell size={20} />
        </button>

        <button className="topbar-user" aria-expanded={open} aria-haspopup="menu" onClick={()=>setOpen(v=>!v)}>
          <span className="topbar-avatar">{name.slice(0,1).toUpperCase()}</span>
          <span>{name}</span>
          <ChevronDown size={15} />
        </button>
        {open&&<><button className="profile-menu-scrim" aria-label="Close account menu" onClick={()=>setOpen(false)}/><section className="profile-menu" role="menu"><div className="profile-menu-head"><strong>{name}</strong><span>{profile?.email||""}</span><small>Role: {role[0].toUpperCase()+role.slice(1)}</small></div><Link role="menuitem" to={`${base}/${role==="admin"?"settings":"profile"}`}><UserRound size={17}/>My Profile</Link><Link role="menuitem" to={`${base}/${role==="admin"?"settings":"profile"}#settings`}><Settings size={17}/>Account Settings</Link><Link role="menuitem" to={`${base}/notifications`}><Bell size={17}/>Notifications</Link><button role="menuitem" className="profile-menu-logout" onClick={()=>{setOpen(false);setLogout(true)}}><LogOut size={17}/>Logout</button></section></>}
      </div>
      <LogoutDialog open={logout} onCancel={()=>setLogout(false)}/>
    </header>
  );
}
