from rest_framework import pagination, viewsets, serializers
from .models import Product, Review

class ProductSerializer(serializers.ModelSerializer):
    """
    Représentation d'un produit vendable.
    - name: nom commercial
    - price: prix TTC en euros (doit être > 0)
    - created_at: horodatage de création (lecture seule)
    """
    class Meta:
        model = Product
        fields = "__all__"
        read_only_fields = ("created_at",)

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le prix doit être > 0")
        return value
class ReviewPagination(pagination.PageNumberPagination):
    page_size = 10

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)  # Affiche le username
    title = serializers.CharField(max_length=100, required=False)


    class Meta:
        model = Review
        fields = "__all__"
        read_only_fields = ("user", "created_at")

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("La note doit être entre 1 et 5.")
        return value

    def validate(self, attrs):
        # Empêcher un 2e avis sur le même produit par le même user à la création
        request = self.context.get("request")
        if request and request.method == "POST":
            product = attrs.get("product")
            if product and Review.objects.filter(product=product, user=request.user).exists():
                raise serializers.ValidationError("Vous avez déjà laissé un avis pour ce produit.")
        return attrs
