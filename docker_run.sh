echo off
echo "Building a docker image: (docker build --rm -t titanic .)"
echo "----------------------------------"
docker build --rm -t titanic .
echo "----------------------------------"
read -p "Press enter to continue"

echo "Starting the container using the docker image: (docker run -dp 8888:8888 --name=c-titanic titanic)"
echo "----------------------------------"
docker run -dp 8888:8888 --rm --name=c-titanic titanic
read -p "Container is running. Press enter to continue"
docker exec c-titanic jupyter server list
echo "----------------------------------"
echo "Please open click on the link above to open jupiter lab in browser"
echo "----------------------------------"
read -p "Press enter to continue"

echo "----------------------------------"
echo "Stop and delete the container (docker rm -f c-titanic)"
echo "----------------------------------"
docker rm -f c-titanic
echo "----------------------------------"

echo "Delete images (docker image prune and docker image rm titanic)"
read -p "Are you agree to delete those images: titanic? Y/n " a
echo "$a"
if [ $a == "Y" ] || [ $a == "y" ]; then
  docker image prune -f && docker image rm titanic
fi

echo "----------------------------------"
echo "You have got those images:"
docker images
echo "----------------------------------"
echo "-------------END------------------"
