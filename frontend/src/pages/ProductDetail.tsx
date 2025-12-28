import React from 'react';
import { useParams } from 'react-router-dom';
import { useQuery } from 'react-query';
import { productsApi } from '../services/api';

const ProductDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();

  const { data: product, isLoading, error } = useQuery(
    ['product', id],
    () => productsApi.get(Number(id)),
    {
      enabled: !!id,
    }
  );

  const { data: similarProducts } = useQuery(
    ['similar', id],
    () => productsApi.getSimilar(Number(id)),
    {
      enabled: !!id,
    }
  );

  if (isLoading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Product not found.</p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Product Details */}
      <div className="bg-white rounded-lg shadow p-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">
          {product.data.name}
        </h1>
        {product.data.description && (
          <p className="text-gray-600 mb-6">{product.data.description}</p>
        )}
        <div className="flex items-center justify-between border-t pt-6">
          <div>
            <p className="text-sm text-gray-500 mb-1">Current Price</p>
            <p className="text-4xl font-bold text-primary-600">
              ${product.data.current_price?.toFixed(2) || 'N/A'}
            </p>
          </div>
          <div>
            <p className="text-sm text-gray-500 mb-1">Rating</p>
            <div className="flex items-center">
              <span className="text-yellow-400 text-2xl mr-2">★</span>
              <span className="text-2xl font-semibold">
                {product.data.average_rating?.toFixed(1) || 'N/A'}
              </span>
              <span className="text-gray-500 ml-2">
                ({product.data.review_count || 0} reviews)
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Price Trends */}
      {product.data.price_trends && (
        <div className="bg-white rounded-lg shadow p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Price Trends
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-gray-500">Trend</p>
              <p className="text-lg font-semibold capitalize">
                {product.data.price_trends.trend}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Average Price</p>
              <p className="text-lg font-semibold">
                ${product.data.price_trends.average_price?.toFixed(2)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Lowest Price</p>
              <p className="text-lg font-semibold text-green-600">
                ${product.data.price_trends.min_price?.toFixed(2)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Highest Price</p>
              <p className="text-lg font-semibold text-red-600">
                ${product.data.price_trends.max_price?.toFixed(2)}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Similar Products */}
      {similarProducts && similarProducts.data.length > 0 && (
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Similar Products
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {similarProducts.data.map((similar: any) => (
              <div
                key={similar.id}
                className="bg-white rounded-lg shadow p-6"
              >
                <h3 className="font-semibold text-lg mb-2">{similar.name}</h3>
                <p className="text-primary-600 font-bold">
                  ${similar.current_price?.toFixed(2)}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProductDetail;
