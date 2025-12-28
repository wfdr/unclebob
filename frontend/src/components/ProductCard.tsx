import React from 'react';
import { Link } from 'react-router-dom';

interface ProductCardProps {
  product: {
    id: number;
    name: string;
    description?: string;
    current_price?: number;
    average_rating?: number;
    review_count?: number;
  };
}

const ProductCard: React.FC<ProductCardProps> = ({ product }) => {
  return (
    <Link
      to={`/products/${product.id}`}
      className="block bg-white rounded-lg shadow hover:shadow-md transition-shadow p-6"
    >
      <h3 className="text-lg font-semibold text-gray-900 mb-2">
        {product.name}
      </h3>
      {product.description && (
        <p className="text-sm text-gray-600 mb-4 line-clamp-2">
          {product.description}
        </p>
      )}
      <div className="flex items-center justify-between">
        <div>
          {product.current_price !== undefined && (
            <span className="text-xl font-bold text-primary-600">
              ${product.current_price.toFixed(2)}
            </span>
          )}
        </div>
        <div className="flex items-center">
          {product.average_rating !== undefined && (
            <>
              <span className="text-yellow-400 mr-1">★</span>
              <span className="text-sm font-medium text-gray-700">
                {product.average_rating.toFixed(1)}
              </span>
              {product.review_count !== undefined && (
                <span className="text-sm text-gray-500 ml-1">
                  ({product.review_count})
                </span>
              )}
            </>
          )}
        </div>
      </div>
    </Link>
  );
};

export default ProductCard;
