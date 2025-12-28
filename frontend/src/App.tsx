import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from 'react-query';
import Layout from './components/Layout';
import Home from './pages/Home';
import Search from './pages/Search';
import ProductDetail from './pages/ProductDetail';
import Comparison from './pages/Comparison';
import Industries from './pages/Industries';
import CarInsuranceChat from './pages/CarInsuranceChat';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <Routes>
          {/* Car Insurance Chat - Full page experience without Layout */}
          <Route path="/" element={<CarInsuranceChat />} />
          <Route path="/car-insurance" element={<CarInsuranceChat />} />

          {/* Other pages with Layout */}
          <Route path="/home" element={<Layout><Home /></Layout>} />
          <Route path="/search" element={<Layout><Search /></Layout>} />
          <Route path="/products/:id" element={<Layout><ProductDetail /></Layout>} />
          <Route path="/compare" element={<Layout><Comparison /></Layout>} />
          <Route path="/industries" element={<Layout><Industries /></Layout>} />
        </Routes>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
