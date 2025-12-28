import React from 'react';
import { useQuery } from 'react-query';
import { industriesApi } from '../services/api';
import { Link } from 'react-router-dom';

const Industries: React.FC = () => {
  const { data, isLoading } = useQuery('industries', industriesApi.list);

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Browse Industries</h1>

      {isLoading && (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      )}

      {data && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {data.data.map((industry: any) => (
            <Link
              key={industry.id}
              to={`/search?industry_id=${industry.id}`}
              className="bg-white rounded-lg shadow hover:shadow-md transition-shadow p-6"
            >
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                {industry.name}
              </h3>
              {industry.description && (
                <p className="text-gray-600 text-sm">{industry.description}</p>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

export default Industries;
