import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";

interface MenuData {
  restaurant: string;
  categories: {
    name: string;
    items: {
      name: string;
      description: string;
      price: string;
      dietary?: string[];
    }[];
  }[];
}

interface MenuDisplayProps {
  menu: MenuData;
}

export const MenuDisplay = ({ menu }: MenuDisplayProps) => {
  const getDietaryColor = (dietary: string) => {
    switch (dietary) {
      case 'GF': return 'bg-green-100 text-green-800';
      case 'V': return 'bg-blue-100 text-blue-800'; 
      case 'VG': return 'bg-purple-100 text-purple-800';
      case 'DF': return 'bg-orange-100 text-orange-800';
      default: return 'bg-muted text-muted-foreground';
    }
  };

  return (
    <Card className="p-6">
      <div className="mb-4">
        <h3 className="font-bold text-xl text-foreground">{menu.restaurant} Menu</h3>
        <p className="text-base text-muted-foreground">Standardized format with dietary information</p>
      </div>

      <div className="space-y-6">
        {menu.categories.map((category, categoryIndex) => (
          <div key={categoryIndex}>
            <h4 className="font-semibold text-foreground text-lg mb-3 border-b border-border pb-1">
              {category.name}
            </h4>
            
            <div className="space-y-4">
              {category.items.map((item, itemIndex) => (
                <div key={itemIndex} className="flex justify-between items-start gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <h5 className="font-medium text-foreground text-base">{item.name}</h5>
                      {item.dietary && (
                        <div className="flex gap-1">
                          {item.dietary.map((diet, dietIndex) => (
                            <Badge 
                              key={dietIndex}
                              className={`text-xs px-1.5 py-0.5 ${getDietaryColor(diet)}`}
                              variant="secondary"
                            >
                              {diet}
                            </Badge>
                          ))}
                        </div>
                      )}
                    </div>
                    <p className="text-base text-muted-foreground">{item.description}</p>
                  </div>
                  <div className="font-semibold text-primary text-base">{item.price}</div>
                </div>
              ))}
            </div>
            
            {categoryIndex < menu.categories.length - 1 && (
              <Separator className="mt-6" />
            )}
          </div>
        ))}
      </div>

      <div className="mt-6 text-sm text-muted-foreground">
        <div className="flex gap-4">
          <span><Badge className="bg-green-100 text-green-800 text-xs mr-1" variant="secondary">GF</Badge>Gluten Free</span>
          <span><Badge className="bg-blue-100 text-blue-800 text-xs mr-1" variant="secondary">V</Badge>Vegetarian</span>
          <span><Badge className="bg-purple-100 text-purple-800 text-xs mr-1" variant="secondary">VG</Badge>Vegan</span>
          <span><Badge className="bg-orange-100 text-orange-800 text-xs mr-1" variant="secondary">DF</Badge>Dairy Free</span>
        </div>
      </div>
    </Card>
  );
};