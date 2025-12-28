import React from 'react';
import { Link } from 'react-router-dom';

const industries = [
  { name: 'Insurance', icon: '🛡️', slug: 'insurance' },
  { name: 'Utilities', icon: '⚡', slug: 'utilities' },
  { name: 'Telecommunications', icon: '📱', slug: 'telecommunications' },
  { name: 'Travel', icon: '✈️', slug: 'travel' },
  { name: 'Financial Services', icon: '💰', slug: 'financial-services' },
  { name: 'Automotive', icon: '🚗', slug: 'automotive' },
  { name: 'Healthcare', icon: '🏥', slug: 'healthcare' },
  { name: 'Shopping', icon: '🛍️', slug: 'shopping' },
  { name: 'Streaming', icon: '📺', slug: 'streaming' },
  { name: 'Education', icon: '📚', slug: 'education' },
];

const Home: React.FC = () => {
  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <div className="text-center space-y-4">
        <h1 className="text-5xl font-bold text-gray-900">
          Find the Best Deals with AI
        </h1>
        <p className="text-xl text-gray-600 max-w-3xl mx-auto">
          Compare products and services across multiple industries with AI-powered
          recommendations, price predictions, and personalized insights.
        </p>
        <div className="max-w-2xl mx-auto">
          <Link
            to="/search"
            className="inline-block bg-primary-600 text-white px-8 py-3 rounded-lg text-lg font-semibold hover:bg-primary-700 transition-colors"
          >
            Start Comparing
          </Link>
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-primary-600 text-3xl mb-4">🤖</div>
          <h3 className="text-xl font-semibold mb-2">AI Recommendations</h3>
          <p className="text-gray-600">
            Get personalized suggestions based on your preferences and behavior
          </p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-primary-600 text-3xl mb-4">📊</div>
          <h3 className="text-xl font-semibold mb-2">Price Predictions</h3>
          <p className="text-gray-600">
            See price trends and forecasts to make informed decisions
          </p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-primary-600 text-3xl mb-4">💬</div>
          <h3 className="text-xl font-semibold mb-2">AI Assistant</h3>
          <p className="text-gray-600">
            Chat with our AI to get instant help finding what you need
          </p>
        </div>
      </div>

      {/* Industries */}
      <div>
        <h2 className="text-3xl font-bold text-gray-900 mb-6">
          Browse by Industry
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          {industries.map((industry) => (
            <Link
              key={industry.slug}
              to={`/search?industry=${industry.slug}`}
              className="bg-white p-6 rounded-lg shadow hover:shadow-md transition-shadow text-center"
            >
              <div className="text-4xl mb-2">{industry.icon}</div>
              <h3 className="font-semibold text-gray-900">{industry.name}</h3>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Home;
