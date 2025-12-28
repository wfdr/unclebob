import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { searchApi } from '../services/api';
import ProductCard from '../components/ProductCard';

const Search: React.FC = () => {
  const [query, setQuery] = useState('');
  const [searchTerm, setSearchTerm] = useState('');

  const { data, isLoading, error } = useQuery(
    ['search', searchTerm],
    () => searchApi.search(searchTerm),
    {
      enabled: searchTerm.length > 0,
    }
  );

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      setSearchTerm(query.trim());
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-4">
          Search Products & Services
        </h1>
        <form onSubmit={handleSearch} className="flex space-x-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search for products, services, or categories..."
            className="flex-1 px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-600"
          />
          <button
            type="submit"
            className="px-8 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-semibold"
          >
            Search
          </button>
        </form>
      </div>

      {isLoading && (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">
            An error occurred while searching. Please try again.
          </p>
        </div>
      )}

      {data && data.data.length > 0 && (
        <div>
          <p className="text-gray-600 mb-4">
            Found {data.data.length} results for "{searchTerm}"
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {data.data.map((product: any) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        </div>
      )}

      {data && data.data.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-600 text-lg">
            No results found for "{searchTerm}". Try a different search term.
          </p>
        </div>
      )}
    </div>
  );
};

export default Search;
