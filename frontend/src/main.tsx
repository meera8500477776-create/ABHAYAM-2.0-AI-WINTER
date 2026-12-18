import React from 'react';
import {createRoot} from 'react-dom/client';
import {BrowserRouter,Routes,Route,Link,NavLink} from 'react-router-dom';
import {Snowflake,ArrowRight} from 'lucide-react';
import './styles.css';
import Events from './Events';
import Booking from './Booking';
import Join from './Join';
import Dashboard from './Dashboard';
import Captions from './Captions';
import Radar from './Radar';
import Communication from './Communication';
import Festive from './Festive';
import Assistant from './Assistant';
import Safety from './Safety';
import Gestures from './Gestures';
import Organiser from './Organiser';
import Settings,{applyPreferences,readPreferences} from './Settings';
applyPreferences(readPreferences());
const pages=[['/events','Explore events'],['/events/aurora/book','Concert booking'],['/join','Join event'],['/dashboard','Dashboard'],['/captions','Live captions'],['/sound-radar','Sound radar'],['/communication','Communication hub'],['/festive','Festive experience'],['/assistant','AI assistant'],['/safety','Safety centre'],['/gestures','Gesture studio'],['/organiser','Organiser dashboard'],['/settings','Accessibility settings']];
function Snow(){return <div className="snow" aria-hidden="true">{Array.from({length:40},(_,i)=><span key={i} style={{left:(i*37%100)+'%',animationDelay:-(i%13)+'s',animationDuration:(8+i%10)+'s',width:2+i%4,height:2+i%4}}/>)}</div>}
function Landing(){return <main id="main"><div className="hero"><div className="aurora" aria-hidden="true"/><Snow/><section className="hero-content"><p className="eyebrow">WINTER WITHOUT BARRIERS</p><h1>Experience winter<br/><em>beyond sound.</em></h1><p>Discover inclusive celebrations, accessible concerts and new ways to connect.</p><div className="actions"><Link className="primary" to="/events">Explore events <ArrowRight size={18}/></Link><Link className="secondary" to="/join">Join an event</Link></div></section></div><section className="landing-events"><p className="eyebrow">DISCOVER WINTER</p><h2>Celebrations for everyone.</h2><article className="event-feature"><img src="/winter-stage.svg" alt="Illustrated winter concert stage"/><div><p className="eyebrow">DEMO EVENT · 20 DECEMBER</p><h3>Aurora Winter Music Festival</h3><p>Live captions, visual music and accessible event assistance.</p><Link className="secondary" to="/events">Explore the festival <ArrowRight size={18}/></Link></div></article><p className="landing-note">Built for deaf and hard-of-hearing attendees. Designed to welcome everyone.</p></section></main>}
function Workspace({title}:{title:string}){return <div className="workspace"><nav aria-label="Feature navigation">{pages.map(([path,label])=><NavLink end key={path} to={path}>{label}</NavLink>)}</nav><main id="main" className="panel"><p className="eyebrow">ABHAYAM / WINTER</p>{title==='Explore events'?<Events/>:title==='Concert booking'?<Booking/>:title==='Join event'?<Join/>:title==='Dashboard'?<Dashboard/>:title==='Live captions'?<Captions/>:title==='Sound radar'?<Radar/>:title==='Communication hub'?<Communication/>:title==='Festive experience'?<Festive/>:title==='AI assistant'?<Assistant/>:title==='Safety centre'?<Safety/>:title==='Gesture studio'?<Gestures/>:title==='Organiser dashboard'?<Organiser/>:title==='Accessibility settings'?<Settings/>:<><h1>{title}</h1><p>This feature screen is reserved for the next implementation milestone.</p></>}</main></div>}
function App(){return <><a className="skip" href="#main">Skip to content</a><header><Link className="brand" to="/"><Snowflake/> ABHAYAM <small>2.0</small></Link><nav aria-label="Main navigation"><Link to="/events">Events</Link><Link to="/join">Join</Link><Link to="/settings">Accessibility</Link></nav></header><Routes><Route path="/" element={<Landing/>}/>{pages.map(([path,title])=><Route key={path} path={path==='/events/aurora/book'?'/events/:id/book':path} element={<Workspace title={title}/>}/>)}<Route path="*" element={<Workspace title="Page not found"/>}/></Routes></>}
createRoot(document.getElementById('root')!).render(<React.StrictMode><BrowserRouter><App/></BrowserRouter></React.StrictMode>);
