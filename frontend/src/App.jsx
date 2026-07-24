import { BrowserRouter, Route, Routes } from "react-router-dom";
import Home from "./pages/Home/Home.jsx";
import Generate from "./pages/Generate/Generate.jsx";
import Result from "./pages/Result/Result.jsx";
import NotFound from "./pages/NotFound/NotFound.jsx";
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path ="/" element = {<Home />} />
        <Route path ="/generate" element = {<Generate />} />
        <Route path ="/result" element = {<Result />} />
        <Route path ="*" element = {<NotFound />} />
      </Routes>  
    </BrowserRouter>
  );
}

export default App
