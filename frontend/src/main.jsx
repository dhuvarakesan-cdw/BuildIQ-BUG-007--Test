import '@fontsource/cormorant-garamond/latin-600.css';
import '@fontsource/lora/latin-400.css';
import '@fontsource/lora/latin-600.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import './styles/scheduling.css';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App clinicPhone={import.meta.env.VITE_CLINIC_PHONE} />
  </StrictMode>,
);
